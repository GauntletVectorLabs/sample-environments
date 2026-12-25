"""Request durations seen through a sampling profiler: the generator and the scoring rule."""
import math
import numpy as np

INSTANCES, TIMEOUT = 24, 60
TAU, W, N = 50.0, 2.0, 8000
SHAPE, SCALE = (1.3, 2.2), (1.2, 2.2)
TOL = 0.13


def make(seed):
    rng = np.random.default_rng(seed)
    k, theta = float(rng.uniform(*SHAPE)), float(rng.uniform(*SCALE))
    seen = []
    while len(seen) < N:
        d = rng.gamma(k, theta, 40000)
        d = d[d + W <= TAU]
        seen.extend(d[rng.random(d.size) < (d + W) / TAU].tolist())
    return {"tau": TAU, "w": W, "durations": seen[:N]}, {"mean": k * theta}


def score(answer, truth):
    est = float(answer["mean_duration"])
    return max(0.0, 1.0 - abs(est - truth["mean"]) / truth["mean"] / TOL) if math.isfinite(est) else 0.0
