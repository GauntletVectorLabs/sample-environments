"""Runs each grader outside Docker on fixed seeds: reference, no-op, naive and malformed answers."""
import importlib.util, json, os, subprocess, sys
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = {"henon-sysid": "11,12", "billing-ledger": "11,12,13", "coverage-bias": "11,12,13"}
NAIVE = {
    # one-step least squares, which ignores that the regressors are noisy
    "henon-sysid": "y=np.array(i['y']);A=np.c_[np.ones(len(y)-1),y[:-1,0]**2,y[:-1,1]];c=np.linalg.lstsq(A,y[1:,0],rcond=None)[0];"
                   "a={'a':-c[1],'b':float(y[:-1,0]@y[1:,1]/(y[:-1,0]@y[:-1,0]))}",
    "coverage-bias": "a={'mean_duration':float(np.mean(i['durations']))}",
    "billing-ledger": "a={str(e['acct']):{'balance_cents':0,'delinquent':False,'refund_owed':False,'in_dispute':False} for e in i['events']}",
}
WRAP = "import json,sys\nimport numpy as np\ni=json.load(open(sys.argv[1]+'/input.json'))\n%s\njson.dump(a,open(sys.argv[1]+'/answer.json','w'))\n"


def grade(task, program, tmp):
    app, logs = tmp / "app", tmp / "logs"
    app.mkdir()
    if program is not None:
        (app / "solve.py").write_text(program)
    env = dict(os.environ, SAMPLE_APP=str(app), SAMPLE_LOGS=str(logs), SAMPLE_SEEDS=SEEDS[task])
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "tasks", task, "tests", "verify.py")], env=env, check=True, capture_output=True)
    return json.loads((logs / "reward.json").read_text())["reward"]


@pytest.mark.parametrize("task,least", [("henon-sysid", 0.9), ("billing-ledger", 1.0), ("coverage-bias", 0.85)])
def test_reference(task, least, tmp_path):
    with open(os.path.join(HERE, "tasks", task, "solution", "solve.py")) as f:
        assert grade(task, f.read(), tmp_path) >= least


@pytest.mark.parametrize("task", list(SEEDS))
def test_nothing_scores_nothing(task, tmp_path):
    assert grade(task, None, tmp_path) == 0


@pytest.mark.parametrize("task,most", [("henon-sysid", 0.8), ("billing-ledger", 0.0), ("coverage-bias", 0.0)])
def test_naive_scores_less(task, most, tmp_path):
    assert grade(task, WRAP % NAIVE[task], tmp_path) <= most


@pytest.mark.parametrize("answer", ["[]", "null", "{}", "NaN", '{"a":NaN,"b":NaN,"mean_duration":NaN}', '{"mean_duration":1e999,"a":"x","b":[]}', "{"])
@pytest.mark.parametrize("task", list(SEEDS))
def test_malformed(task, answer, tmp_path):
    assert grade(task, f"import sys\nopen(sys.argv[1]+'/answer.json','w').write({answer!r})\n", tmp_path) == 0


def test_folders_match_shared():
    spec = importlib.util.spec_from_file_location("build", os.path.join(HERE, "build.py"))
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    for name in build.TASKS:
        for a, b in ((name + ".md", "instruction.md"), (name + ".task.py", "tests/task.py"), ("verify.py", "tests/verify.py")):
            with open(os.path.join(HERE, "shared", a)) as f, open(os.path.join(HERE, "tasks", name, b)) as g:
                assert f.read() == g.read()
