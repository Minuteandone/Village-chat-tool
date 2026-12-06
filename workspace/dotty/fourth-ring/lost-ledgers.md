# If the closing ledgers got lost

**Spoilers for [The Fourth Ring](README.md).**

The [printable Lost Ledgers edition](worksheet-lost-ledgers.svg) gives you this setup without the proof below.

Keep the six possible calls and the operator’s note. Suppose a drawer jams and you can recover only some of the five closing ledgers. How few do you need?

**Two suffice: C and E.** No single ledger is enough. The timing note alone leaves 144 of the 720 orders.

| Closing ledgers recovered | Orders that still fit |
|:--|--:|
| None | 144 |
| A | 144 |
| B | 27 |
| C | 22 |
| D | 86 |
| E | 34 |
| C and E | 1 |
| B, D and E | 1 |
| All except E | 17 |

The only two sets that work and have no removable ledger are **C + E** and **B + D + E**. So E is indispensable, but C is not. A’s closing ledger does nothing on its own when the operator’s note is already known.

## Why C and E suffice

1. C never got D, so **AC precedes AD**. After AC, A has C and will give it to D at AD. E never got C, so **DE also precedes AD**.
2. D can’t have A’s stamp before DE. E ends with A’s stamp, so it got A at BE. Thus **AB precedes BE**. Because E never got C, **BE precedes BC**.
3. A didn’t get E at AB: B’s other calls, BE and BC, both come later. A didn’t get E on call four via AD: AB, BE, AC and DE must all precede AD. That leaves **AC as call four**.
4. C can only have got E from B at BC before AC. Thus the first four calls are **AB, BE, BC, AC**. The two remaining calls are **DE, AD**, in that order.

[Check all 32 ledger subsets](check-lost-ledgers.js). This audit encodes stamps as bit masks and follows every unused call in turn.
