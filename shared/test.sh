#!/bin/bash
# Pre-write a zero, so a grader that crashes gives 0 and not an old file.
set -u
mkdir -p /logs/verifier
rm -f /logs/verifier/reward.* /logs/verifier/instances.json
echo 0 > /logs/verifier/reward.txt
chmod -R go-rwx /tests
python3 -I /tests/verify.py
exit 0
