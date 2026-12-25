# Settle a billing ledger under a stated policy

You get about 400 events for 40 accounts, in the order in which they arrived. That is not the order in which they take effect.
Report the final state of every account.

Every event has `id` (unique integer), `acct`, `seq` (arrival position), `eff_day`, `type`, and the fields named below.

## Policy

Treat each account on its own. Apply its events by increasing `eff_day`, ties by increasing `id`. Balances start at 0 and all
money is in whole cents. A `CHARGE` or `FEE` creates a *line item*, known by its event `id`. "Exists" below means already
created at that point of the processing order.

- **CHARGE** `{amount, due_day}`: creates an item. Balance `+= amount`.
- **FEE** `{amount, parent, reason}`: creates an item that is a child of the charge `parent`, whatever the state of that charge.
  Balance `+= amount`. `reason` has no effect.
- **PAYMENT** `{amount}` and **CREDIT** `{amount}`: balance `-= amount`.
- **AMEND** `{target, new_amount}`: ignored if the target does not exist or is reversed. Otherwise the balance changes by
  `new_amount` minus the item's current amount, and `new_amount` becomes its current amount.
- **REVERSE** `{target}`: ignored if the target does not exist or is reversed. Otherwise the target becomes reversed and the
  balance falls by its current amount. The same happens to every existing fee whose `parent` is the target and that is not yet reversed.
- **DISPUTE** `{target}`: ignored if the target does not exist or is reversed. Otherwise the item has an open dispute.
- **RESOLVE** `{target, outcome}`: ignored if the target does not exist. If `outcome` is `"upheld"`, first apply a REVERSE of the
  target. For either outcome (`"upheld"` or `"denied"`), the item then has no open dispute.
- **INTEREST** `{rate_bps}`: let `base` be the balance minus the current amounts of all items that have an open dispute and
  are not reversed. If `base > 0`, the balance grows by `floor(base * rate_bps / 10000)`. Otherwise nothing happens.

After the last event of an account:

- `delinquent`: the balance is above 0, and some charge is not reversed, has no open dispute and has `due_day < 400`.
- `refund_owed`: the balance is below 0.
- `in_dispute`: some item that is not reversed has an open dispute.

## Deliver

`/app/solve.py`, run as `python3 solve.py FOLDER`. It reads `FOLDER/input.json`, which is `{"events": [...]}`, and writes
`FOLDER/answer.json`, with every account number as a string key:

```json
{"0": {"balance_cents": 12345, "delinquent": false, "refund_owed": false, "in_dispute": true}}
```

`balance_cents` must be a JSON integer and the flags JSON booleans.

## Grading

The grader draws 8 new ledgers and runs your program on each, with a limit of 60 seconds. The score of a ledger is the share of
its accounts for which all four values are right. The reward is the mean. A crash, a timeout or a malformed answer scores 0 on
that ledger.

`/app/examples/1`, `/app/examples/2` and `/app/examples/3` each hold an `input.json` with its `truth.json`. Python 3 with numpy and scipy.
