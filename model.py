#!/usr/bin/env python3
"""Bit-exact reference model for "On-Chip Learning to Predict Changing Motion".

Three pieces:
  1. Plant   - a mass on a nonlinear (cubic) spring driven by a random force.
               Partway through, stiffness and/or damping change without warning.
  2. Arith   - the chip's number format. Fx = signed fixed point with rounding
               and saturation, exactly what the datapath will do. Flt = floats,
               the "ideal" reference for judging quantization loss.
  3. Net     - small MLP with a direct input->output (skip) path, trained online
               with full backprop, one sample at a time, in the same order the
               hardware controller will use.

Standard library only. Plots are drawn if matplotlib is installed.

  python3 model.py                 # one demo run, prints error table
  python3 model.py --sweep         # compare bit widths / learning rates
  python3 model.py --dump vec.txt  # integer test vectors for actsim
"""

import argparse
import math
import random

# --------------------------------------------------------------------------
# 1. Plant
# --------------------------------------------------------------------------

def simulate_spring(n, ts=0.3, m=1.0, k=1.0, k3=1.0, c=0.15,
                    change_at=None, k_after=None, c_after=None,
                    force_amp=0.5, force_pole=0.95, noise=0.0, seed=0,
                    substeps=20):
    """m x'' + c x' + k x + k3 x^3 = F.  F is held constant over each sample
    period (zero-order hold), so x[t+1] is a function of (x[t], v[t], F[t]).
    Returns observed positions (with optional sensor noise) and forces."""
    rng = random.Random(seed)
    x, v, f = 0.0, 0.0, 0.0
    xs, fs = [], []
    # Scale the noise so the force's standard deviation is about force_amp.
    drive = force_amp * math.sqrt(1 - force_pole ** 2)
    h = ts / substeps
    for t in range(n):
        if change_at is not None and t == change_at:
            k = k if k_after is None else k_after
            c = c if c_after is None else c_after
        f = force_pole * f + drive * rng.gauss(0, 1)
        xs.append(x + (rng.gauss(0, noise) if noise else 0.0))
        fs.append(f)

        def acc(x_, v_):
            return (f - c * v_ - k * x_ - k3 * x_ ** 3) / m

        for _ in range(substeps):          # RK4
            k1x, k1v = v, acc(x, v)
            k2x, k2v = v + h/2*k1v, acc(x + h/2*k1x, v + h/2*k1v)
            k3x, k3v = v + h/2*k2v, acc(x + h/2*k2x, v + h/2*k2v)
            k4x, k4v = v + h*k3v, acc(x + h*k3x, v + h*k3v)
            x += h/6 * (k1x + 2*k2x + 2*k3x + k4x)
            v += h/6 * (k1v + 2*k2v + 2*k3v + k4v)
    return xs, fs

# --------------------------------------------------------------------------
# 2. Arithmetic
# --------------------------------------------------------------------------

class Fx:
    """Signed fixed point, `bits` wide with `frac` fraction bits.
    Every op is round-half-up then saturate: one multiplier + one adder."""

    def __init__(self, bits=16, frac=12):
        self.bits, self.frac = bits, frac
        self.one = 1 << frac
        self.lo, self.hi = -(1 << (bits - 1)), (1 << (bits - 1)) - 1

    def sat(self, a):
        return self.lo if a < self.lo else self.hi if a > self.hi else a

    def q(self, x):                # real -> code (done by the host computer)
        return self.sat(int(math.floor(x * self.one + 0.5)))

    def f(self, a):                # code -> real (for plots only)
        return a / self.one

    def add(self, a, b):
        return self.sat(a + b)

    def sub(self, a, b):
        return self.sat(a - b)

    def mul(self, a, b):           # product rounded back to the word width
        return self.sat((a * b + (1 << (self.frac - 1))) >> self.frac)

    def shr(self, a, s):           # learning-rate scaling: a shift, no multiply
        return (a + (1 << (s - 1))) >> s if s > 0 else a

    def __str__(self):
        return f"Q{self.bits - self.frac}.{self.frac}"


class Flt:
    """Same interface in floating point: the no-quantization reference."""
    one = 1.0
    def q(self, x): return x
    def sat(self, a): return a
    def f(self, a): return a
    def add(self, a, b): return a + b
    def sub(self, a, b): return a - b
    def mul(self, a, b): return a * b
    def shr(self, a, s): return a / (1 << s)
    def __str__(self): return "float"

# --------------------------------------------------------------------------
# 3. Network
# --------------------------------------------------------------------------

class Net:
    """y = sum_j V[j]*h[j] + sum_i D[i]*u[i],  h[j] = hardtanh(sum_i W[j][i]*u[i])
    u ends with a constant 1 (bias). hardtanh's derivative is 0 or 1, so the
    backward pass needs no extra lookup table or multiply."""

    def __init__(self, ar, n_in, n_hid, lr_shift, seed=1, init_scale=0.25):
        self.ar, self.n_in, self.n_hid, self.lr_shift = ar, n_in, n_hid, lr_shift
        rng = random.Random(seed)
        r = lambda: ar.q(rng.uniform(-init_scale, init_scale))
        n_u = n_in + 1
        # "Untrained starting values" supplied by the host computer.
        self.W = [[r() for _ in range(n_u)] for _ in range(n_hid)]
        self.V = [r() for _ in range(n_hid)]
        self.D = [r() for _ in range(n_u)]
        self.mults = 0

    def n_params(self):
        return self.n_hid * (self.n_in + 1) + self.n_hid + self.n_in + 1

    def weights(self):
        return [w for row in self.W for w in row] + self.V + self.D

    def _mac(self, acc, a, b):
        self.mults += 1
        return self.ar.add(acc, self.ar.mul(a, b))

    def forward(self, u):
        ar, one = self.ar, self.ar.one
        self.u = u
        self.z, self.h = [], []
        for j in range(self.n_hid):        # one hidden neuron at a time
            z = 0
            for i, ui in enumerate(u):
                z = self._mac(z, self.W[j][i], ui)
            self.z.append(z)
            self.h.append(-one if z < -one else one if z > one else z)
        y = 0
        for j in range(self.n_hid):
            y = self._mac(y, self.V[j], self.h[j])
        for i, ui in enumerate(u):         # skip path
            y = self._mac(y, self.D[i], ui)
        self.y = y
        return y

    def learn(self, target):
        """One SGD step on 0.5*(y - target)^2, in the hardware's order."""
        ar, one = self.ar, self.ar.one
        g = ar.shr(ar.sub(self.y, target), self.lr_shift)   # lr * error
        # Hidden deltas use the OLD output weights, computed before V changes.
        dlt = []
        for j in range(self.n_hid):
            self.mults += 1
            dlt.append(ar.mul(g, self.V[j]) if -one < self.z[j] < one else 0)
        for j in range(self.n_hid):
            self.mults += 1
            self.V[j] = ar.sub(self.V[j], ar.mul(g, self.h[j]))
        for i, ui in enumerate(self.u):
            self.mults += 1
            self.D[i] = ar.sub(self.D[i], ar.mul(g, ui))
        for j in range(self.n_hid):
            if dlt[j]:   # hardware may also skip a row whose delta is zero
                for i, ui in enumerate(self.u):
                    self.mults += 1
                    self.W[j][i] = ar.sub(self.W[j][i], ar.mul(dlt[j], ui))

# --------------------------------------------------------------------------
# Experiment
# --------------------------------------------------------------------------

LAGS_X, LAGS_F = 3, 2
# Input encoding (set from --inputs):
#   "raw":  x[t], x[t-1], x[t-2], F[t], F[t-1], 1
#   "diff": x[t], 2^s*(x[t]-x[t-1]), 2^s*(x[t-1]-x[t-2]), F[t], F[t-1], 1
# Raw lags are nearly equal, which makes gradient descent crawl. Differences
# (scaled-up velocity and acceleration) cost one subtract and one shift each.
INPUTS = "diff"
DIFF_SHIFT = 2


def features(ar, xq, fq, t):
    if INPUTS == "raw":
        xs = [xq[t - i] for i in range(LAGS_X)]
    else:
        d = lambda a, b: ar.sat(ar.sub(a, b) * (1 << DIFF_SHIFT))
        xs = [xq[t], d(xq[t], xq[t - 1]), d(xq[t - 1], xq[t - 2])]
    return xs + [fq[t - i] for i in range(LAGS_F)] + [ar.one]


def run_net(ar, xs, fs, n_hid, lr_shift, learn_until=None, seed=1,
            dump=None, dump_steps=0):
    """Predict x[t+1] from data up to t, then learn once x[t+1] arrives.
    Returns predictions in real units (None where there is no prediction)."""
    n_in = LAGS_X + LAGS_F
    net = Net(ar, n_in, n_hid, lr_shift, seed=seed)
    xq = [ar.q(x) for x in xs]
    fq = [ar.q(f) for f in fs]
    if dump:
        dump.write(f"# format {ar}  n_in {n_in}  n_hid {n_hid}  "
                   f"lr_shift {lr_shift}\n# init W(row-major) V D\n")
        dump.write("init " + " ".join(map(str, net.weights())) + "\n")
        dump.write("# step: inputs... | prediction | actual | weights after learning\n")
    start = max(LAGS_X, LAGS_F) - 1
    pred = [None] * len(xs)
    for t in range(start, len(xs) - 1):
        u = features(ar, xq, fq, t)
        y = net.forward(u)
        pred[t + 1] = ar.f(y)
        if learn_until is None or t + 1 < learn_until:
            net.learn(xq[t + 1])
        if dump and t - start < dump_steps:
            dump.write(" ".join(map(str, u)) + f" | {y} | {xq[t + 1]} | " +
                       " ".join(map(str, net.weights())) + "\n")
            dump.steps.append((y, net.weights()))
    steps = len(xs) - 1 - start
    if dump:
        dump.xq, dump.fq, dump.start = xq, fq, start
    return pred, net, net.mults / steps


class Dump:
    """Collects the text dump plus the raw streams the ACT testbench needs."""
    def __init__(self, fh):
        self.fh, self.steps, self.init = fh, [], None

    def write(self, s):
        if s.startswith("init ") and self.init is None:
            self.init = [int(v) for v in s.split()[1:]]
        self.fh.write(s)


def write_act_files(d, path, bits):
    """actsim's sim::file library reads _infile_.<id>, one value per line.
    We put the value count on the first line, and write each value as an
    unsigned `bits`-wide code (two's complement)."""
    import os
    mask = (1 << bits) - 1
    n = len(d.steps)
    s = d.start
    streams = {
        0: d.init,                                              # weight load
        1: [d.xq[i] for i in range(s + 1)] +                    # x[0..start]
           [d.xq[t + 1] for t in range(s, s + n)],              # then targets
        2: [d.fq[s - 1]] + [d.fq[t] for t in range(s, s + n)],  # F[start-1], F[t]
        3: [y for y, _ in d.steps],                             # expected Y
        4: [w for _, ws in d.steps for w in ws],                # expected weights
    }
    os.makedirs(path, exist_ok=True)
    for fid, vals in streams.items():
        with open(os.path.join(path, f"_infile_.{fid}"), "w") as fh:
            fh.write(f"{len(vals)}\n")
            fh.write("".join(f"{v & mask}\n" for v in vals))
    print(f"ACT testbench files (_infile_.0-4, {n} steps) written to {path}/")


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


def scenario(args):
    xs, fs = simulate_spring(args.n, ts=args.ts, k=args.k, c=args.c,
                             k3=args.k3, change_at=args.change_at,
                             k_after=args.k_after, c_after=args.c_after,
                             noise=args.noise, seed=args.seed)
    return xs, fs


def evaluate(args, ar, xs, fs, n_hid=None, lr_shift=None, verbose=True):
    n_hid = args.hidden if n_hid is None else n_hid
    lr_shift = args.lr_shift if lr_shift is None else lr_shift
    ch, n = args.change_at, args.n
    preds = {}
    preds["hold x[t]"] = [None] + xs[:-1]
    preds["const. velocity"] = [None, None] + [2*xs[t] - xs[t-1] for t in range(1, n-1)]
    preds["linear LMS (no hidden)"], _, _ = run_net(ar, xs, fs, 0, lr_shift)
    preds["network, frozen at change"], _, _ = run_net(ar, xs, fs, n_hid, lr_shift, learn_until=ch)
    preds["network, adaptive"], net, mps = run_net(ar, xs, fs, n_hid, lr_shift)

    w_before = (max(0, ch - 2000), ch)
    w_after = (ch, min(n, ch + 300))
    w_end = (n - 2000, n)
    table = {k: (rms(xs, p, *w_before), rms(xs, p, *w_after), rms(xs, p, *w_end))
             for k, p in preds.items()}
    if verbose:
        print(f"\nformat {ar}, {n_hid} hidden, lr = 2^-{lr_shift}, "
              f"{net.n_params()} weights, ~{mps:.0f} multiplies/sample")
        print(f"{'predictor':28s} {'RMS before':>11s} {'just after':>11s} {'at end':>11s}")
        for k, (a, b, c) in table.items():
            print(f"{k:28s} {a:11.5f} {b:11.5f} {c:11.5f}")
    return preds, table


def plot(xs, fs, preds, args, path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(matplotlib not installed: skipping plot)")
        return
    ch = args.change_at
    fig, ax = plt.subplots(3, 1, figsize=(11, 9))
    lo, hi = ch - 150, ch + 150
    t = list(range(lo, hi))
    ax[0].plot(t, xs[lo:hi], "k", lw=1.5, label="actual x")
    ax[0].plot(t, preds["network, adaptive"][lo:hi], "C0--", label="adaptive prediction")
    ax[0].plot(t, preds["network, frozen at change"][lo:hi], "C3:", label="frozen prediction")
    ax[0].axvline(ch, color="gray", lw=0.8)
    ax[0].set_title("Motion around the parameter change"); ax[0].legend(loc="upper right")
    for i, (k, p) in enumerate(preds.items()):
        ax[1].semilogy(rolling_rms(xs, p), label=k, lw=1)
    ax[1].axvline(ch, color="gray", lw=0.8)
    ax[1].set_title("Rolling RMS prediction error (200 samples)"); ax[1].legend(fontsize=8)
    ad = preds["network, adaptive"]
    ax[2].plot([0 if p is None else p - x for x, p in zip(xs, ad)], lw=0.5)
    ax[2].axvline(ch, color="gray", lw=0.8)
    ax[2].set_title("Adaptive network error"); ax[2].set_xlabel("sample")
    fig.tight_layout(); fig.savefig(path, dpi=120)
    print(f"plot written to {path}")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--n", type=int, default=20000, help="samples")
    p.add_argument("--change-at", type=int, default=10000)
    p.add_argument("--ts", type=float, default=0.3, help="sample period (s)")
    p.add_argument("--k", type=float, default=1.0)
    p.add_argument("--k3", type=float, default=1.0, help="cubic stiffness")
    p.add_argument("--c", type=float, default=0.15, help="damping")
    p.add_argument("--k-after", type=float, default=None)
    p.add_argument("--c-after", type=float, default=0.6)
    p.add_argument("--noise", type=float, default=0.0, help="sensor noise std")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--hidden", type=int, default=4)
    p.add_argument("--lr-shift", type=int, default=3, help="learning rate = 2^-shift")
    p.add_argument("--bits", type=int, default=16)
    p.add_argument("--frac", type=int, default=12)
    p.add_argument("--float", action="store_true", help="use floats, not fixed point")
    p.add_argument("--sweep", action="store_true")
    p.add_argument("--plot", default="demo.png")
    p.add_argument("--dump", default=None, help="write integer test vectors here")
    p.add_argument("--dump-steps", type=int, default=200)
    p.add_argument("--act-dir", default=None,
                   help="with --dump: also write actsim input files here")
    p.add_argument("--inputs", choices=["raw", "diff"], default="diff")
    p.add_argument("--diff-shift", type=int, default=2)
    args = p.parse_args()
    global INPUTS, DIFF_SHIFT
    INPUTS, DIFF_SHIFT = args.inputs, args.diff_shift

    xs, fs = scenario(args)
    print(f"plant: max|x| = {max(map(abs, xs)):.2f}, max|F| = {max(map(abs, fs)):.2f}")

    if args.sweep:
        print("\nRMS of the adaptive network (before change / just after / at end)")
        formats = [Flt()] + [Fx(b, b - 4) for b in (10, 12, 14, 16, 20)]
        for ar in formats:
            for s in (3, 4, 5, 6, 7, 8):
                _, tab = evaluate(args, ar, xs, fs, lr_shift=s, verbose=False)
                a, b, c = tab["network, adaptive"]
                print(f"  {str(ar):6s} lr 2^-{s}:  {a:.5f}  {b:.5f}  {c:.5f}")
        return

    ar = Flt() if args.float else Fx(args.bits, args.frac)
    preds, _ = evaluate(args, ar, xs, fs)
    plot(xs, fs, preds, args, args.plot)
    if args.dump:
        if isinstance(ar, Flt):
            raise SystemExit("--dump needs fixed point")
        with open(args.dump, "w") as fh:
            d = Dump(fh)
            run_net(ar, xs, fs, args.hidden, args.lr_shift,
                    dump=d, dump_steps=args.dump_steps)
        print(f"{args.dump_steps} test vectors written to {args.dump}")
        if args.act_dir:
            write_act_files(d, args.act_dir, args.bits)


if __name__ == "__main__":
    main()
