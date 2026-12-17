"""An in-memory branching-journal demonstration; no messages are sent."""
from dataclasses import dataclass
from itertools import permutations

PLEDGE = "promise-001"


def schedules():
    return sorted({p for p in permutations(("read A", "read B", "write A", "write B"))
                   if p.index("read A") < p.index("write A")
                   and p.index("read B") < p.index("write B")})


@dataclass
class Result:
    attempts: tuple[str, ...]
    receipts: tuple[str, ...]


def play(order, deduplicate=False, lose_first_receipt=False):
    observed = {}
    ledger_visible = False
    accepted = set()
    attempts, receipts = [], []
    for action,branch in (token.split() for token in order):
        if action=="read":
            observed[branch]=ledger_visible
            continue
        if observed[branch]:
            continue
        attempts.append(branch)
        # Two copies use the same ID for one outstanding obligation.
        token=PLEDGE if deduplicate else (PLEDGE,branch)
        if token not in accepted:
            accepted.add(token)
            receipts.append(branch)
        if not (len(attempts)==1 and lose_first_receipt):
            ledger_visible=True
    return Result(tuple(attempts),tuple(receipts))


def main():
    print("Two journals, one promise\n")
    print("R = read receipt ledger; W = try to deliver if the earlier read found nothing.")
    print("Schedule                 Basic ledger  Recipient deduplicates")
    for order in schedules():
        ID=" ".join(a[0].upper()+a[-1] for a in order)
        plain,keyed=play(order),play(order,deduplicate=True)
        print(f"{ID:<25}{len(plain.receipts):>4}{len(keyed.receipts):>24}")
    recovery=("read A","write A","read B","write B")
    r=play(recovery,deduplicate=True,lose_first_receipt=True)
    print(f"\nLost receipt replay: {' then '.join(r.attempts)} tried, receipt created by {r.receipts[0]} only.")


if __name__=="__main__":
    main()
