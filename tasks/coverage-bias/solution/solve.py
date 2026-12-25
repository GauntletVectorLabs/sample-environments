"""A request is captured with probability (d + w) / tau, so captured durations follow (d + w) f(d) up to a constant.
Under that density the mean of 1 / (d + w) is 1 / (E[d] + w), which gives E[d] without knowing f."""
import json, os, sys
import numpy as np

with open(os.path.join(sys.argv[1], "input.json")) as f:
    inp = json.load(f)
d, w = np.asarray(inp["durations"]), inp["w"]
with open(os.path.join(sys.argv[1], "answer.json"), "w") as f:
    json.dump({"mean_duration": float(1.0 / np.mean(1.0 / (d + w)) - w)}, f)
