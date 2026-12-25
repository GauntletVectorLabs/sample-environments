"""Hénon map with measurement noise: the generator and the scoring rule."""
import math
import numpy as np

INSTANCES, TIMEOUT = 8, 120
N, SIGMA, BURN = 1980, 0.08, 500
A_RANGE, B_RANGE = (1.0, 1.4), (0.2, 0.35)
TOL_A, TOL_B = 0.05, 0.02


def make(seed):
    rng = np.random.default_rng(seed)
    while True:                                        # redraw until the orbit stays bounded
        a, b = float(rng.uniform(*A_RANGE)), float(rng.uniform(*B_RANGE))
        x, z = rng.uniform(-0.3, 0.3, 2)
        orbit = np.empty((BURN + N, 2))
        for t in range(BURN + N):
            orbit[t] = x, z
            x, z = 1.0 - a * x * x + z, b * x
            if not abs(x) < 50:
                break
        else:
            break
    y = orbit[BURN:] + rng.normal(0.0, SIGMA, (N, 2))
    return {"y": y.tolist(), "sigma": SIGMA, "a_range": A_RANGE, "b_range": B_RANGE}, {"a": a, "b": b}


def score(answer, truth):
    ea, eb = float(answer["a"]) - truth["a"], float(answer["b"]) - truth["b"]
    if not (math.isfinite(ea) and math.isfinite(eb)):
        return 0.0
    return math.exp(-0.5 * (ea / TOL_A) ** 2 - 0.5 * (eb / TOL_B) ** 2)
