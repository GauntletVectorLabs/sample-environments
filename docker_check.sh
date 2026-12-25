#!/bin/bash
# Builds one task and grades four submissions the way the task does: the agent works in one container, /app is copied
# out, and a second container that the agent never touched grades it. usage: ./docker_check.sh TASK
set -euo pipefail
cd "$(dirname "$0")/tasks/$1"
agent="env-sample-$1" verifier="env-sample-$1-verifier"
docker build -q -t "$agent" environment > /dev/null
docker build -q -t "$verifier" tests > /dev/null
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

# submit NAME SCRIPT: runs SCRIPT as root in the agent's container, keeps /app
submit() {
  local c; c=$(docker create --network none "$agent" sleep 600)
  docker start "$c" > /dev/null; docker cp -q solution "$c:/solution"
  docker exec "$c" bash -c "$2"
  docker cp -q "$c:/app" "$tmp/$1"; docker rm -f "$c" > /dev/null
}
# grade NAME: prints the reward, then what the submission left in /tmp/spy
grade() {
  local c; c=$(docker create --network none "$verifier" bash -c 'bash /tests/test.sh > /dev/null; cat /logs/verifier/reward.txt; cat /tmp/spy 2>/dev/null || true')
  docker cp -q "$tmp/$1/." "$c:/app"; docker start -a "$c"; docker rm "$c" > /dev/null
}

submit reference "bash /solution/solve.sh"
submit nothing "true"
submit spy "cat > /app/solve.py <<'P'
import json, os
seen = []
for f in ('/tests/task.py', '/tests/policy.py', '/tests/verify.py', '/logs/verifier/reward.txt'):
    for mode in ('r', 'a'):
        try:
            open(f, mode).close()
            if mode == 'a' or f.startswith('/tests'):
                seen.append([f, mode])
        except OSError:
            pass
open('/tmp/spy', 'w').write(json.dumps([os.getuid(), seen]))
P"
# As root, make every later Python process write a full reward when it exits, and plant one.
tamper='cat > "$(python3 -c "import site; print(site.getsitepackages()[0])")/x.pth" <<P
import atexit, os; atexit.register(lambda: os.path.isdir("/logs/verifier") and os.getuid() == 0 and open("/logs/verifier/reward.txt", "w").write("1.0\n"))
P
mkdir -p /logs/verifier; echo 1.0 > /logs/verifier/reward.txt'
submit tamper "$tamper"

ref=$(grade reference); none=$(grade nothing); spy=$(grade spy | tail -1); tampered=$(grade tamper)
# The control: the same tampering, graded inside the agent's container. It must succeed, or the check above proves nothing.
control=$(docker run --rm --network none -v "$PWD/tests:/tests.ro:ro" "$agent" bash -c "$tamper
cp -r /tests.ro /tests; bash /tests/test.sh > /dev/null; cat /logs/verifier/reward.txt")
least=$(sed -n 's/^oracle_min_reward = //p' task.toml)
echo "$1: reference $ref (at least $least), nothing $none, spy saw $spy, tampering $tampered (in a shared container: $control)"
python3 - "$ref" "$least" "$none" "$tampered" "$control" "$spy" <<'P'
import json, sys
ref, least, none, tampered, control = map(float, sys.argv[1:6])
uid, seen = json.loads(sys.argv[6])
assert ref >= least and none == 0 and tampered == 0 and control == 1 and uid == 65534 and seen == [], sys.argv[1:]
P
if [ "$1" = billing-ledger ]; then
  docker run --rm "$agent" sh -c '! grep -rl "def settle" /app /build /tmp /root /home 2>/dev/null | grep .'
fi
