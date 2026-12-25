# Recover the parameters of a noisy chaotic map

The system is the Hénon map

```
x[t+1] = 1 - a * x[t]^2 + z[t]
z[t+1] = b * x[t]
```

You see 1,980 consecutive states after a burn-in of 500 steps. Independent Gaussian noise with standard deviation
0.08 has been added to both coordinates. The noise is in the measurement only and never enters the dynamics.
`a` is uniform on [1.0, 1.4] and `b` on [0.2, 0.35]. Pairs whose orbit leaves |x| < 50 are redrawn.

## Deliver

`/app/solve.py`, run as `python3 solve.py FOLDER`. It reads `FOLDER/input.json`, with `y` (a list of `[x, z]` pairs),
`sigma`, `a_range` and `b_range`, and writes `FOLDER/answer.json`:

```json
{"a": 1.23, "b": 0.31}
```

## Grading

The grader draws 8 new instances and runs your program on each, with a limit of 120 seconds and one thread.
The score of an instance is `exp(-((a_hat - a) / 0.05)^2 / 2 - ((b_hat - b) / 0.02)^2 / 2)`. The reward is the mean.
A crash, a timeout or a malformed answer scores 0 on that instance.

`/app/task.py` is the generator and the scoring rule. `python3 example.py SEED FOLDER` writes a practice instance with its
truth, and `python3 example.py --score FOLDER` scores your answer to it. `/app/example` holds one. Python 3 with numpy and scipy.
