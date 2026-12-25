"""Verifier shared by the three tasks. Draws fresh instances, runs /app/solve.py on each, writes the mean score.

The truth of an instance exists only in this process's memory. Seeds come from the operating system, so there is no
list of seeds to find. Set SAMPLE_SEEDS="1,2,3" to grade on chosen seeds when you want to repeat a run.
"""
import json, math, os, secrets, shutil, signal, stat, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import task  # noqa: E402  the task's generator and scoring rule

APP = os.environ.get("SAMPLE_APP", "/app")
LOGS = os.environ.get("SAMPLE_LOGS", "/logs/verifier")
NOBODY = 65534


def run_solver(public):
    """The solver's answer, or None. It runs as `nobody`, in an empty folder, with a time limit."""
    work = tempfile.mkdtemp(prefix="case-")
    try:
        app = os.path.join(work, "app")
        shutil.copytree(APP, app, symlinks=True)
        out = os.path.join(work, "out")
        os.mkdir(out)
        with open(os.path.join(out, "input.json"), "w") as f:
            json.dump(public, f)
        drop = {}
        if os.geteuid() == 0:
            for root, dirs, files in os.walk(work):
                for name in [root] + [os.path.join(root, n) for n in dirs + files]:
                    os.lchown(name, NOBODY, NOBODY)
            drop = {"user": NOBODY, "group": NOBODY, "extra_groups": []}
        env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": out, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
        p = subprocess.Popen([sys.executable, os.path.join(app, "solve.py"), out], cwd=out, env=env, start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **drop)
        try:
            p.wait(timeout=task.TIMEOUT)
        except subprocess.TimeoutExpired:
            return None
        finally:
            try:
                os.killpg(p.pid, signal.SIGKILL)      # also ends anything the solver left running
            except (ProcessLookupError, PermissionError):
                pass
            p.wait()
        path = os.path.join(out, "answer.json")
        info = os.lstat(path)
        if not stat.S_ISREG(info.st_mode) or info.st_size > 5_000_000:
            return None
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError, RecursionError):
        return None
    finally:
        shutil.rmtree(work, ignore_errors=True)


def score(answer, truth):
    try:
        s = float(task.score(answer, truth))
    except Exception:  # noqa: BLE001 - a malformed answer earns nothing and never stops the grader
        return 0.0
    return min(1.0, max(0.0, s)) if math.isfinite(s) else 0.0


def main():
    chosen = os.environ.get("SAMPLE_SEEDS", "")
    seeds = [int(s) for s in chosen.split(",") if s] or [secrets.randbits(62) for _ in range(task.INSTANCES)]
    scores = []
    for seed in seeds:
        public, truth = task.make(seed)
        scores.append(score(run_solver(json.loads(json.dumps(public))), truth))
        print(f"seed {seed}: {scores[-1]:.4f}", flush=True)
    reward = sum(scores) / len(scores)
    os.makedirs(LOGS, exist_ok=True)
    with open(os.path.join(LOGS, "reward.json"), "w") as f:
        json.dump({"reward": reward}, f)
    with open(os.path.join(LOGS, "instances.json"), "w") as f:
        json.dump([{"seed": s, "score": x} for s, x in zip(seeds, scores)], f, indent=1)
    with open(os.path.join(LOGS, "reward.txt"), "w") as f:
        f.write(f"{reward:.6f}\n")
    print(f"reward {reward:.4f} over {len(scores)} instances")


if __name__ == "__main__":
    main()
