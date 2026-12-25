"""The policy of the instruction. The agent does not get this file."""

FINAL_DAY = 400


def reverse(items, target):
    """Reverse an item and the live fees that hang on it. Returns the cents to take off the balance."""
    if target not in items or items[target]["reversed"]:
        return 0
    off = 0
    for i, o in items.items():
        if (i == target or o["parent"] == target) and not o["reversed"]:
            o["reversed"] = True
            off += o["amount"]
    return off


def settle(events):
    """The policy of the instruction, for the events of one account."""
    items, balance = {}, 0
    for e in sorted(events, key=lambda e: (e["eff_day"], e["id"])):
        kind, item = e["type"], items.get(e.get("target"))
        if kind in ("CHARGE", "FEE"):
            items[e["id"]] = dict(amount=e["amount"], kind=kind, parent=e.get("parent"), due=e.get("due_day"), reversed=False, disputed=False)
            balance += e["amount"]
        elif kind in ("PAYMENT", "CREDIT"):
            balance -= e["amount"]
        elif kind == "AMEND" and item and not item["reversed"]:
            balance += e["new_amount"] - item["amount"]
            item["amount"] = e["new_amount"]
        elif kind == "REVERSE":
            balance -= reverse(items, e["target"])
        elif kind == "DISPUTE" and item and not item["reversed"]:
            item["disputed"] = True
        elif kind == "RESOLVE" and item:
            if e["outcome"] == "upheld":
                balance -= reverse(items, e["target"])
            item["disputed"] = False
        elif kind == "INTEREST":
            base = balance - sum(o["amount"] for o in items.values() if o["disputed"] and not o["reversed"])
            balance += max(base, 0) * e["rate_bps"] // 10000
    live = [o for o in items.values() if not o["reversed"]]
    late = any(o["kind"] == "CHARGE" and not o["disputed"] and o["due"] < FINAL_DAY for o in live)
    return dict(balance_cents=balance, delinquent=balance > 0 and late, refund_owed=balance < 0, in_dispute=any(o["disputed"] for o in live))
