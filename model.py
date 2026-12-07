#!/usr/bin/env python3
"""Bit-exact reference model for "On-Chip Learning to Predict Changing Motion".

Design (team spec):
  * Plant:   x'' = u - c*x' - k*x - alpha*x^3, driven by a random force u.
             c, k, alpha can change mid-run without telling the chip.
  * Inputs:  4 recent position/force pairs = 8 inputs
             x[t], F[t], x[t-1], F[t-1], x[t-2], F[t-2], x[t-3], F[t-3]
  * Network: 8 inputs -> 8 ReLU hidden neurons (each with a bias) -> 1 output,
             plus a learned direct input->output path and an output bias.
             64 + 8 + 8 + 8 + 1 = 89 parameters.
  * Numbers: 18-bit signed fixed point, Q4.14 (16384 = 1.0). Every op is
             round-half-up then saturate.
  * Learning: full backprop every sample, learning rate 1/8 = shift by 3.

The chip is a compute engine with no weight storage: the PC holds the 89
weights and streams them through the input pins every sample. Per sample:
  PC -> chip: 8 inputs, then the weights   chip -> PC: prediction p of x[t+1]
  PC -> chip: actual y = x[t+1], then the weights again
  chip -> PC: every updated weight (e = y - p and backprop done on chip)
Exact token order: engine_streams() here and the comment in act/nn.act.

  python3 model.py                       # demo run, error table, plot
  python3 model.py --sweep               # learning rate x bit width
  python3 model.py --dump vectors.txt --act-dir act   # vectors for actsim
"""
import argparse
import math
import os
import random

# --------------------------------------------------------------------------
# Plant
# --------------------------------------------------------------------------

def parse_change(s):
    """'10000:c=0.6,k=2' -> (10000, {'c': 0.6, 'k': 2.0})"""
    t, rest = s.split(":")
    d = {}
    for kv in rest.split(","):
        key, val = kv.split("=")
        key = key.strip()
        if key not in ("c", "k", "alpha"):
            raise SystemExit(f"unknown plant parameter {key!r} (use c, k, alpha)")
        d[key] = float(val)
    return int(t), d


def simulate_spring(n, ts=0.3, c=0.15, k=1.0, alpha=1.0, changes=(),
                    force_amp=0.5, force_pole=0.95, noise=0.0, seed=0,
                    substeps=20):
    """Unit mass. The force is held constant over each sample period, so
    x[t+1] depends only on the state at t and F[t]. Returns observed
    positions (with optional sensor noise) and forces."""
    rng = random.Random(seed)
    p = dict(c=c, k=k, alpha=alpha)
    changes = dict(changes)
    x = v = f = 0.0
    xs, fs = [], []
    drive = force_amp * math.sqrt(1 - force_pole ** 2)
    h = ts / substeps
    for t in range(n):
        if t in changes:
            p.update(changes[t])
        f = force_pole * f + drive * rng.gauss(0, 1)
        xs.append(x + (rng.gauss(0, noise) if noise else 0.0))
        fs.append(f)

        def acc(x_, v_):
            return f - p["c"] * v_ - p["k"] * x_ - p["alpha"] * x_ ** 3

        for _ in range(substeps):          # RK4
            k1x, k1v = v, acc(x, v)
            k2x, k2v = v + h/2*k1v, acc(x + h/2*k1x, v + h/2*k1v)
            k3x, k3v = v + h/2*k2v, acc(x + h/2*k2x, v + h/2*k2v)
            k4x, k4v = v + h*k3v, acc(x + h*k3x, v + h*k3v)
            x += h/6 * (k1x + 2*k2x + 2*k3x + k4x)
            v += h/6 * (k1v + 2*k2v + 2*k3v + k4v)
    return xs, fs

# --------------------------------------------------------------------------
# Arithmetic
# --------------------------------------------------------------------------

class Fx:
    """Signed fixed point, `bits` wide with `frac` fraction bits.
    Each op is round-half-up then saturate, exactly what the datapath does."""

    def __init__(self, bits=18, frac=14):
        self.bits, self.frac = bits, frac
        self.one = 1 << frac
        self.lo, self.hi = -(1 << (bits - 1)), (1 << (bits - 1)) - 1

    def sat(self, a):
        return self.lo if a < self.lo else self.hi if a > self.hi else a

    def q(self, x):                # real -> code (done by the PC)
        return self.sat(int(math.floor(x * self.one + 0.5)))

    def f(self, a):                # code -> real
        return a / self.one

    def add(self, a, b):
        return self.sat(a + b)

    def sub(self, a, b):
        return self.sat(a - b)

    def mul(self, a, b):
        return self.sat((a * b + (1 << (self.frac - 1))) >> self.frac)

    def shr(self, a, s):           # learning rate: a shift, no multiplier
        return (a + (1 << (s - 1))) >> s if s > 0 else a

    def __str__(self):
        return f"Q{self.bits - self.frac}.{self.frac}"


class Flt:
    """Same interface in floating point: the no-quantization reference."""
    one = 1.0
    def q(self, x): return x
    def f(self, a): return a
    def sat(self, a): return a
    def add(self, a, b): return a + b
    def sub(self, a, b): return a - b
    def mul(self, a, b): return a * b
    def shr(self, a, s): return a / (1 << s)
    def __str__(self): return "float"

# --------------------------------------------------------------------------
# Network
# --------------------------------------------------------------------------

class Net:
    """a[j] = ReLU(B[j] + sum_i W[j][i]*u[i])
       p    = C + sum_j V[j]*a[j] + sum_i D[i]*u[i]
    n_hid = 0 gives the adaptive linear (LMS) baseline in the same format."""

    def __init__(self, ar, n_in, n_hid, lr_shift, seed=1, init_scale=0.25):
        self.ar, self.n_in, self.n_hid, self.lr_shift = ar, n_in, n_hid, lr_shift
        rng = random.Random(seed)
        r = lambda: ar.q(rng.uniform(-init_scale, init_scale))
        # Small random starting values, sent by the PC after reset.
        self.W = [[r() for _ in range(n_in)] for _ in range(n_hid)]
        self.B = [r() for _ in range(n_hid)]
        self.V = [r() for _ in range(n_hid)]
        self.D = [r() for _ in range(n_in)]
        self.C = r()
        self.mults = 0

    def weights(self):
        """Load / readback order: W (row-major), B, V, D, C."""
        return [w for row in self.W for w in row] + self.B + self.V + self.D + [self.C]

    def _mac(self, acc, a, b):
        self.mults += 1
        return self.ar.add(acc, self.ar.mul(a, b))

    def forward(self, u):
        self.u = u
        self.z, self.a = [], []
        for j in range(self.n_hid):        # one hidden neuron at a time
            z = self.B[j]
            for i, ui in enumerate(u):
                z = self._mac(z, self.W[j][i], ui)
            self.z.append(z)
            self.a.append(z if z > 0 else 0)
        p = self.C
        for j in range(self.n_hid):
            p = self._mac(p, self.V[j], self.a[j])
        for i, ui in enumerate(u):         # direct linear path
            p = self._mac(p, self.D[i], ui)
        self.p = p
        return p

    def learn(self, y):
        """One gradient step on 0.5*(y - p)^2, in the hardware's order."""
        ar = self.ar
        e = ar.sub(y, self.p)
        g = ar.shr(e, self.lr_shift)                  # eta * e
        # Hidden blame uses the OLD output weights, so compute it first.
        # ReLU slope is 1 if z > 0, else 0.
        dl = []
        for j in range(self.n_hid):
            self.mults += 1
            dl.append(ar.mul(g, self.V[j]) if self.z[j] > 0 else 0)
        for j in range(self.n_hid):
            self.mults += 1
            self.V[j] = ar.add(self.V[j], ar.mul(g, self.a[j]))
        for i, ui in enumerate(self.u):
            self.mults += 1
            self.D[i] = ar.add(self.D[i], ar.mul(g, ui))
        self.C = ar.add(self.C, g)
        for j in range(self.n_hid):
            for i, ui in enumerate(self.u):
                self.mults += 1
                self.W[j][i] = ar.add(self.W[j][i], ar.mul(dl[j], ui))
            self.B[j] = ar.add(self.B[j], dl[j])

# --------------------------------------------------------------------------
# Experiment
# --------------------------------------------------------------------------

def features(xq, fq, t, n_lags):
    """x[t], F[t], x[t-1], F[t-1], ...  (the 8 values the PC sends)"""
    return [v for k in range(n_lags) for v in (xq[t - k], fq[t - k])]


def run_net(ar, xs, fs, n_lags, n_hid, lr_shift, learn_until=None, seed=1,
            record_steps=0):
    """Predict x[t+1] from data up to t, then learn once x[t+1] arrives.
    Returns predictions (real units), the net, mults/sample, and a record
    of the first `record_steps` steps for the bit-exact testbench."""
    net = Net(ar, 2 * n_lags, n_hid, lr_shift, seed=seed)
    xq = [ar.q(x) for x in xs]
    fq = [ar.q(f) for f in fs]
    rec = {"init": net.weights(), "steps": []}
    start = n_lags - 1
    pred = [None] * len(xs)
    for t in range(start, len(xs) - 1):
        u = features(xq, fq, t, n_lags)
        p = net.forward(u)
        pred[t + 1] = ar.f(p)
        if learn_until is None or t + 1 < learn_until:
            net.learn(xq[t + 1])
        if len(rec["steps"]) < record_steps:
            rec["steps"].append((u, p, xq[t + 1], net.weights()))
    return pred, net, net.mults / (len(xs) - 1 - start), rec


def rms(xs, ps, a, b):
    e = [(p - x) ** 2 for x, p in zip(xs[a:b], ps[a:b]) if p is not None]
    return math.sqrt(sum(e) / len(e)) if e else float("nan")


def rolling_rms(xs, ps, w=200):
    out, acc, q = [], 0.0, []
    for x, p in zip(xs, ps):
        e = 0.0 if p is None else (p - x) ** 2
        q.append(e); acc += e
        if len(q) > w:
            acc -= q.pop(0)
        out.append(math.sqrt(acc / len(q)))
    return out


def windows(args):
    n = args.n
    ch = [t for t, _ in args.change]
    first = ch[0] if ch else n
    w = [("startup", 0, 500), ("before change", max(0, first - 2000), first)]
    for i, t in enumerate(ch):
        w.append((f"after change {i+1}" if len(ch) > 1 else "just after", t, min(n, t + 300)))
    w.append(("at end", n - 2000, n))
    return w


def evaluate(args, ar, xs, fs, lr_shift=None, verbose=True):
    lr = args.lr_shift if lr_shift is None else lr_shift
    first = args.change[0][0] if args.change else None
    preds = {}
    preds["persistence"] = [None] + xs[:-1]
    preds["adaptive linear LMS"], _, _, _ = run_net(ar, xs, fs, args.lags, 0, lr)
    preds["chip, frozen at change"], _, _, _ = run_net(ar, xs, fs, args.lags,
                                                       args.hidden, lr, learn_until=first)
    preds["chip, adaptive"], net, mps, _ = run_net(ar, xs, fs, args.lags, args.hidden, lr)
    ws = windows(args)
    table = {k: [rms(xs, p, a, b) for _, a, b in ws] for k, p in preds.items()}
    if verbose:
        print(f"\nformat {ar}, {2*args.lags} inputs, {args.hidden} hidden, "
              f"lr = 1/{1 << lr}, {len(net.weights())} parameters, "
              f"{mps:.0f} multiplies/sample")
        print(f"{'RMS error':24s}" + "".join(f"{name:>15s}" for name, _, _ in ws))
        for k, row in table.items():
            print(f"{k:24s}" + "".join(f"{v:15.5f}" for v in row))
    return preds, table


def plot(xs, preds, args, path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(matplotlib not installed: skipping plot)")
        return
    ch = [t for t, _ in args.change]
    fig = plt.figure(figsize=(12, 9))
    gs = fig.add_gridspec(2, 2)
    snaps = [("Startup", 0, 300)] + [(f"Around change at {t}", t - 150, t + 150) for t in ch[:1]]
    for k, (title, lo, hi) in enumerate(snaps):
        ax = fig.add_subplot(gs[0, k])
        t = list(range(lo, hi))
        ax.plot(t, xs[lo:hi], "k", lw=1.5, label="actual")
        ax.plot(t, preds["chip, adaptive"][lo:hi], "C0--", label="chip (adaptive)")
        if lo > 0:
            ax.plot(t, preds["chip, frozen at change"][lo:hi], "C3:", label="learning frozen")
        for c in ch:
            if lo <= c < hi:
                ax.axvline(c, color="gray", lw=0.8)
        ax.set_title(f"Motion tracking: {title}"); ax.set_xlabel("sample")
        ax.legend(loc="upper right", fontsize=8)
    ax = fig.add_subplot(gs[1, :])
    for k, p in preds.items():
        ax.semilogy(rolling_rms(xs, p), label=k, lw=1)
    for c in ch:
        ax.axvline(c, color="gray", lw=0.8)
    ax.set_title("Rolling RMS prediction error (200 samples)")
    ax.set_xlabel("sample"); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=120)
    print(f"plot written to {path}")


def write_vectors(rec, ar, args, path):
    with open(path, "w") as fh:
        fh.write(f"# format {ar}  inputs {2*args.lags}  hidden {args.hidden}  "
                 f"lr 1/{1 << args.lr_shift}\n")
        fh.write("# weight order: W (hidden-major, 8 per neuron), B, V, D, C\n")
        fh.write("init " + " ".join(map(str, rec["init"])) + "\n")
        fh.write("# step: 8 inputs | prediction p | actual y | weights after learning\n")
        for u, p, y, w in rec["steps"]:
            fh.write(" ".join(map(str, u)) + f" | {p} | {y} | " +
                     " ".join(map(str, w)) + "\n")
    print(f"{len(rec['steps'])} test vectors written to {path}")


def split_weights(w, n_in, n_hid):
    """Flat weights() list -> W rows, B, V, D, C."""
    nw = n_hid * n_in
    W = [w[j * n_in:(j + 1) * n_in] for j in range(n_hid)]
    B = w[nw:nw + n_hid]
    V = w[nw + n_hid:nw + 2 * n_hid]
    D = w[nw + 2 * n_hid:nw + 2 * n_hid + n_in]
    C = w[-1]
    return W, B, V, D, C


def engine_streams(rec, n_in, n_hid):
    """The engine's IN and OUT token streams (see act/nn.act). The PC holds
    the weights and streams them in; the engine streams the updates out."""
    ins, outs = [], []
    before = rec["init"]
    for u, p, y, after in rec["steps"]:
        W, B, V, D, C = split_weights(before, n_in, n_hid)
        W2, B2, V2, D2, C2 = split_weights(after, n_in, n_hid)
        ins += u                                     # inputs
        for j in range(n_hid):                       # forward, hidden
            ins += [B[j]] + W[j]
        ins += [C] + V + D                           # forward, output
        outs += [p]                                  # prediction
        ins += [y]                                   # actual
        for j in range(n_hid):                       # learning, per neuron
            ins += [V[j], B[j]] + W[j]
            outs += [V2[j], B2[j]] + W2[j]
        ins += D + [C]
        outs += D2 + [C2]
        before = after
    return ins, outs


def write_act_files(rec, bits, path, n_in, n_hid):
    """actsim's sim::file library reads _infile_.<id>, one value per line.
    First line = number of values; values are two's complement written as
    unsigned `bits`-wide codes.
      _infile_.0 : everything the PC sends on IN
      _infile_.1 : everything the engine should send on OUT"""
    mask = (1 << bits) - 1
    ins, outs = engine_streams(rec, n_in, n_hid)
    streams = {0: ins, 1: outs}
    for old in ("_infile_.2", "_infile_.3", "_infile_.4"):   # old 5-file format
        if os.path.exists(os.path.join(path, old)):
            os.remove(os.path.join(path, old))
    os.makedirs(path, exist_ok=True)
    for fid, vals in streams.items():
        with open(os.path.join(path, f"_infile_.{fid}"), "w") as fh:
            fh.write(f"{len(vals)}\n")
            fh.write("".join(f"{v & mask}\n" for v in vals))
    print(f"actsim files _infile_.0 (IN, {len(ins)} values) and _infile_.1 "
          f"(expected OUT, {len(outs)} values), {len(rec['steps'])} steps, written to {path}/")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--n", type=int, default=20000, help="samples")
    p.add_argument("--ts", type=float, default=0.3, help="sample period (s)")
    p.add_argument("--c", type=float, default=0.15, help="damping")
    p.add_argument("--k", type=float, default=1.0, help="linear stiffness")
    p.add_argument("--alpha", type=float, default=1.0, help="cubic stiffness")
    p.add_argument("--change", type=parse_change, action="append",
                   help="plant change, e.g. 10000:c=0.6 (repeatable). "
                        "Default: 10000:c=0.6")
    p.add_argument("--noise", type=float, default=0.0, help="sensor noise std")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--lags", type=int, default=4, help="position/force pairs")
    p.add_argument("--hidden", type=int, default=8)
    p.add_argument("--lr-shift", type=int, default=3, help="learning rate = 2^-shift")
    p.add_argument("--bits", type=int, default=18)
    p.add_argument("--frac", type=int, default=14)
    p.add_argument("--float", action="store_true", help="use floats, not fixed point")
    p.add_argument("--sweep", action="store_true")
    p.add_argument("--plot", default="demo.png")
    p.add_argument("--dump", default=None, help="write integer test vectors here")
    p.add_argument("--dump-steps", type=int, default=200)
    p.add_argument("--act-dir", default=None,
                   help="with --dump: also write actsim input files here")
    args = p.parse_args()
    if args.change is None:
        args.change = [(10000, {"c": 0.6})]
    args.change.sort()

    xs, fs = simulate_spring(args.n, ts=args.ts, c=args.c, k=args.k,
                             alpha=args.alpha, changes=args.change,
                             noise=args.noise, seed=args.seed)
    print(f"plant: max|x| = {max(map(abs, xs)):.2f}, max|F| = {max(map(abs, fs)):.2f}, "
          f"changes: {args.change}")

    if args.sweep:
        names = [n for n, _, _ in windows(args)]
        print("\nRMS of the adaptive chip: " + " / ".join(names))
        for ar in [Flt()] + [Fx(b, b - 4) for b in (14, 16, 18, 20)]:
            for s in (2, 3, 4, 5, 6):
                _, tab = evaluate(args, ar, xs, fs, lr_shift=s, verbose=False)
                row = tab["chip, adaptive"]
                print(f"  {str(ar):6s} lr 1/{1 << s:<3d}" + "".join(f"{v:10.5f}" for v in row))
        return

    ar = Flt() if args.float else Fx(args.bits, args.frac)
    preds, _ = evaluate(args, ar, xs, fs)
    plot(xs, preds, args, args.plot)
    if args.dump:
        if isinstance(ar, Flt):
            raise SystemExit("--dump needs fixed point")
        _, _, _, rec = run_net(ar, xs, fs, args.lags, args.hidden, args.lr_shift,
                               record_steps=args.dump_steps)
        write_vectors(rec, ar, args, args.dump)
        if args.act_dir:
            write_act_files(rec, args.bits, args.act_dir, 2 * args.lags, args.hidden)


if __name__ == "__main__":
    main()
