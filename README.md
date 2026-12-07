# On-Chip Learning to Predict Changing Motion

ECE 4260 final project, Landon Hellman & Mert Tarim.

An asynchronous learning engine: it predicts a nonlinear spring's motion,
and computes the error, the backprop and every weight update itself, so it
re-learns after the physics changes. The PC only simulates the spring,
holds the weights, and draws the plots.

## Design

| | |
|---|---|
| Plant | x'' = u − c·x' − k·x − α·x³ (PC simulates it) |
| Inputs | 4 recent position/force pairs: x[t], F[t], …, x[t−3], F[t−3] |
| Network | 8 inputs → 8 ReLU hidden (with biases) → 1 output, plus learned direct path and output bias: **89 weights** |
| Numbers | 18-bit Q4.14 (16384 = 1.0), round half up, saturate |
| Learning | Full backprop every sample, η = 1/8 (a 3-bit shift) |
| Chip | Compute engine only. No weight storage: the PC streams weights in through the input pins and gets the updated weights back |

### Engine protocol (one `IN` channel, one `OUT` channel)

Per sample:

| Dir | Tokens | |
|---|---|---|
| IN | u[0..7] | inputs |
| IN | for each hidden j: B[j], W[j][0..7] | forward, hidden |
| IN | C, V[0..7], D[0..7] | forward, output |
| OUT | p | prediction of x[t+1] |
| IN | y | actual x[t+1] |
| IN | for each hidden j: V[j], B[j], W[j][0..7]; then D[0..7], C | current weights again |
| OUT | V'[j], B'[j], W'[j][0..7] …; D'[0..7], C' | one update per weight received; C' last = done |

That is 187 tokens in and 90 out per sample. On-chip state is only the
current example: 8 inputs, 8 hidden outputs and a few scratch words.

## Files

| File | What it is |
|---|---|
| `model.py` | Python reference: plant, bit-exact fixed-point network, baselines, plots, test vectors |
| `act/nn.act` | Arithmetic functions (`fadd`, `fsub`, `fmul`, `fshr`, `sat`) and the `engine` CHP process |
| `act/tb.act` | actsim testbench: plays the PC from a file and checks every engine output |
| `vectors.txt` | Human-readable test vectors (inputs, prediction, actual, weights after learning) |
| `act/_infile_.0`, `_infile_.1` | The `IN` stream and the expected `OUT` stream, for actsim's `sim::file` |

## Python model

```bash
python3 model.py                       # demo run: error table + demo.png
python3 model.py --sweep               # learning rate x bit width
python3 model.py --change 10000:c=0.6 --change 15000:k=2   # several changes
python3 model.py --noise 0.01          # noisy sensor
python3 model.py --dump vectors.txt --act-dir act          # test vectors
```

Plots need matplotlib (`python3 -m pip install --user matplotlib`).

## Bit-exact check in actsim

Uses the course Docker image (`cadtools:latest`). From the repo root:

```bash
python3 model.py --dump vectors.txt --act-dir act
docker run --rm -v "$PWD/act":/work -w /work cadtools:latest \
  bash -lc 'printf "cycle\nexit\n" | $ACT_HOME/bin/actsim tb.act tb'
```

Expected last line:

```
PASS: all 18000 outputs (200 samples) match model.py
```

A mismatch prints the sample and token (0 = prediction, 1–89 = updated
weights in protocol order). If you change the network, number format or
learning rate in `model.py`, change the matching `pint` constants at the top
of `act/nn.act` and regenerate the vectors.
