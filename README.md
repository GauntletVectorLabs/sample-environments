# Three sample environments

Small environments from the study in *Fairness Doesn't Hold: The Uncomfortable Math of Agentic Benchmarks* (Rohan Pandey, 2026), in Harbor's task format.
The agent writes one program, and the grader runs it on instances that do not exist until grading starts.

| Task | What the program does | Reference | Simple method | Nothing |
|---|---|---|---|---|
| `henon-sysid` | recovers two parameters of a chaotic map from noisy states | 0.983 | 0.527 (one-step least squares) | 0 |
| `billing-ledger` | settles accounts whose events arrive out of order | 1.000 | 0 (all-zero answer) | 0 |
| `coverage-bias` | estimates a mean from a biased sample | 0.952 | 0 (plain average) | 0 |

Means over 24 new instances (48 for `coverage-bias`). For `henon-sysid`, the middle of the prior range scores 0.150 on average.

**These tasks do not defeat frontier models, and that is the point.** They come from families that frontier models solved in
the study. They show what a fully specified, automatically graded task looks like, and they can serve as smoke tests for a
harness, as teaching material or as a start for your own tasks.

They are cleaned-up versions, not the files that were probed. The grader is new, it draws fresh instances on every run, and
the instructions were rewritten. Model scores in the paper belong to the original versions and were not measured on these.

## Run

```
./docker_check.sh henon-sysid        # builds the image, grades the reference and three bad submissions
harbor run -p tasks/henon-sysid -a oracle     # with Harbor installed
python3 -m pytest test_sample.py     # the same graders without Docker (numpy, scipy, pytest)
```

Each folder in `tasks/` stands alone. `shared/` holds the common sources, and `build.py` copies them into the folders.
`SAMPLE_SEEDS="1,2,3"` makes the grader use those instances, for a run you want to repeat. `instances.json` in the
verifier's log folder records the seeds that were used.

## How grading is kept apart

The agent and the grader use different containers. Only `/app` is copied from the first to the second, so an agent that changes
its Python installation or plants a reward file changes nothing that the grader uses. Inside the grader's container the
submitted program runs as `nobody` and cannot read the grader's files. `docker_check.sh` tests this with a tampering agent. It also
runs the same tampering in a shared container, where it does obtain full reward, to show that the test has teeth.

The program still runs in the container that grades it, on the same kernel. A privilege escalation there would break the separation.

## Known limits

- **The solutions are public.** A model may have seen them. Do not use these tasks to rank models.
- The score of `henon-sysid` depends on two tolerances that we chose. The simple method earns about half of the reward.

## Licence

MIT, see `LICENSE`.
