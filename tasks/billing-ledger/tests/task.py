"""Billing ledger with out-of-order events: the generator and the scoring rule. The policy is in policy.py."""
import numpy as np
from policy import settle

INSTANCES, TIMEOUT = 8, 60
ACCOUNTS = 40


def events_of(rng, n_accounts=ACCOUNTS):
    events = []            # flat, in ARRIVAL order (seq = index)
    gid = [0]
    def add(acct, eff_day, typ, **f):
        e = dict(id=gid[0], acct=acct, eff_day=int(eff_day), type=typ)
        e.update(f); events.append(e); gid[0] += 1; return e["id"]
    for acct in range(n_accounts):
        charges = []       # ids of charges on this account
        # 2-4 base charges
        ncharge = int(rng.integers(2, 5))
        for _ in range(ncharge):
            day = int(rng.integers(1, 360))
            amt = int(rng.integers(5000, 50000))
            due = day + int(rng.integers(20, 120))
            cid = add(acct, day, "CHARGE", amount=amt, due_day=due)
            charges.append(cid)
            if rng.random() < 0.5:
                add(acct, day + int(rng.integers(5, 40)), "FEE",
                    amount=int(rng.integers(1000, 4000)), parent=cid, reason="late")
        # payments / credits
        for _ in range(int(rng.integers(1, 4))):
            add(acct, int(rng.integers(50, 380)), "PAYMENT", amount=int(rng.integers(3000, 40000)))
        if rng.random() < 0.4:
            add(acct, int(rng.integers(50, 380)), "CREDIT", amount=int(rng.integers(500, 5000)))
        # interest ticks
        for _ in range(int(rng.integers(1, 4))):
            add(acct, int(rng.integers(30, 390)), "INTEREST", rate_bps=int(rng.choice([150, 200, 250, 300])))
        # amendments / reversals / disputes targeting existing charges/fees
        amendable = list(charges)
        if rng.random() < 0.7 and amendable:
            tid = int(rng.choice(amendable))
            add(acct, int(rng.integers(100, 300)), "AMEND", target=tid,
                new_amount=int(rng.integers(5000, 50000)))
        if rng.random() < 0.5 and amendable:
            tid = int(rng.choice(amendable))
            add(acct, int(rng.integers(100, 300)), "REVERSE", target=tid)
        if rng.random() < 0.5 and amendable:
            tid = int(rng.choice(amendable))
            d_disp = int(rng.integers(80, 250))
            add(acct, d_disp, "DISPUTE", target=tid)
            if rng.random() < 0.75:
                outcome = "upheld" if rng.random() < 0.5 else "denied"
                add(acct, d_disp + int(rng.integers(20, 100)), "RESOLVE", target=tid, outcome=outcome)
    # shuffle into a realistic ARRIVAL order that is NOT effective order
    order = rng.permutation(len(events))
    log = []
    for seq, idx in enumerate(order):
        e = dict(events[idx]); e["seq"] = seq
        log.append(e)
    return log


def make(seed):
    events = events_of(np.random.default_rng(seed))
    accounts = {}
    for e in events:
        accounts.setdefault(str(e["acct"]), []).append(e)
    return {"events": events}, {a: settle(es) for a, es in accounts.items()}


def score(answer, truth):
    right = 0
    for a, want in truth.items():
        got = answer.get(a)
        right += isinstance(got, dict) and all(type(got.get(k)) is type(v) and got[k] == v for k, v in want.items())
    return right / len(truth)
