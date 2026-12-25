# Estimate a mean duration from a sampling profiler

A service handles requests whose durations `d` are independent draws from one unknown continuous distribution. A profiler
fires at ticks spaced `tau` apart. A request that starts at `s` is captured if and only if a tick falls in `[s - w, s + d]`:
during the request, or up to `w` before it starts. The phase of the ticks is uniform, and `d + w <= tau` for every request.
The duration of a captured request is measured exactly.

You get 8,000 captured durations. Estimate the mean duration of **all** requests, not only of the captured ones.

## Deliver

`/app/solve.py`, run as `python3 solve.py FOLDER`. It reads `FOLDER/input.json`, with `tau`, `w` and `durations`, and writes
`FOLDER/answer.json`:

```json
{"mean_duration": 2.71}
```

## Grading

The grader draws 24 new instances and runs your program on each, with a limit of 60 seconds and one thread. The score of an
instance is `max(0, 1 - (|estimate - mean| / mean) / 0.13)`. The reward is the mean. A crash, a timeout or a malformed answer
scores 0 on that instance.

`/app/task.py` is the generator and the scoring rule, so the family of the distribution can be read there. The reference
solution does not use it. `python3 example.py SEED FOLDER` writes a practice instance with its truth, and
`python3 example.py --score FOLDER` scores your answer to it. `/app/example` holds one. Python 3 with numpy and scipy.
