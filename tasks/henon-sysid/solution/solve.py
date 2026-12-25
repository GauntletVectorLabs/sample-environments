"""Multiple shooting: short segments with free starting states, one (a, b) shared by all, fitted by least squares.

One-step regression is biased, because the regressors carry noise. Shooting the whole orbit at once fails, because
the map is chaotic. Segments of a few steps avoid both.
"""
import json, os, sys
import numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix


def fit(y, start, L):
    K = len(y) // L
    first = np.arange(K) * L
    pattern = lil_matrix((K * L * 2, 2 + 2 * K), dtype=np.uint8)
    pattern[:, :2] = 1
    for k in range(K):
        pattern[k * L * 2:(k + 1) * L * 2, 2 + 2 * k:4 + 2 * k] = 1

    def residual(p):
        a, b = p[:2]
        x, z = p[2::2].copy(), p[3::2].copy()
        r = np.empty((K, L, 2))
        for j in range(L):
            r[:, j, 0], r[:, j, 1] = x - y[first + j, 0], z - y[first + j, 1]
            x, z = 1.0 - a * x * x + z, b * x
        return r.ravel()

    f = least_squares(residual, np.r_[start, y[first].ravel()], jac_sparsity=pattern.tocsr(), x_scale="jac", max_nfev=200)
    return f.x[:2], f.cost


def main(folder):
    with open(os.path.join(folder, "input.json")) as f:
        inp = json.load(f)
    y = np.asarray(inp["y"])
    (a0, a1), (b0, b1) = inp["a_range"], inp["b_range"]
    starts = [((a0 + a1) / 2, (b0 + b1) / 2), (a0, b0), (a1, b1), (a0, b1)]
    a, b = min((fit(y, s, 4) for s in starts), key=lambda r: r[1])[0]
    with open(os.path.join(folder, "answer.json"), "w") as f:
        json.dump({"a": float(a), "b": float(b)}, f)


main(sys.argv[1])
