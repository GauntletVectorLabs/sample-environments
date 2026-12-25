"""Reads the events, applies the policy account by account, writes the final states. Independent of the grader's code."""
import json, os, sys
from collections import defaultdict

with open(os.path.join(sys.argv[1], "input.json")) as f:
    events = json.load(f)["events"]
events.sort(key=lambda e: (e["eff_day"], e["id"]))
balance, items = defaultdict(int), defaultdict(dict)


def reverse(acct, target):
    if target in items[acct] and not items[acct][target]["gone"]:
        for i, it in items[acct].items():
            if not it["gone"] and target in (i, it["parent"]):
                it["gone"] = True
                balance[acct] -= it["amount"]


for e in events:
    a, t = e["acct"], e["type"]
    it = items[a].get(e.get("target"))
    live = it is not None and not it["gone"]
    if t in ("CHARGE", "FEE"):
        items[a][e["id"]] = {"amount": e["amount"], "parent": e.get("parent"), "due": e.get("due_day"), "gone": False, "open": False}
        balance[a] += e["amount"]
    elif t in ("PAYMENT", "CREDIT"):
        balance[a] -= e["amount"]
    elif t == "AMEND":
        if live:
            balance[a] += e["new_amount"] - it["amount"]
            it["amount"] = e["new_amount"]
    elif t == "REVERSE":
        reverse(a, e["target"])
    elif t == "DISPUTE":
        if live:
            it["open"] = True
    elif t == "RESOLVE":
        if it is not None:
            if e["outcome"] == "upheld":
                reverse(a, e["target"])
            it["open"] = False
    elif t == "INTEREST":
        base = balance[a] - sum(x["amount"] for x in items[a].values() if x["open"] and not x["gone"])
        if base > 0:
            balance[a] += base * e["rate_bps"] // 10000

answer = {}
for a in {e["acct"] for e in events}:
    live = [x for x in items[a].values() if not x["gone"]]
    answer[str(a)] = {
        "balance_cents": balance[a],
        "delinquent": balance[a] > 0 and any(x["due"] is not None and x["due"] < 400 and not x["open"] for x in live),
        "refund_owed": balance[a] < 0,
        "in_dispute": any(x["open"] for x in live),
    }
with open(os.path.join(sys.argv[1], "answer.json"), "w") as f:
    json.dump(answer, f)
