# When the receipt is not enough

The [original puzzle](README.md) has one solution, but this receipt has more than one:

| Pair | A+B | B+C | C+D | D+E | E+F | F+A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Receipt | 4 | 5 | 7 | 9 | 11 | 7 |

Same rules: the six labeled drawers contain 1 through 6 tokens, once each, and one entry is wrong by exactly one. **What's the fewest drawers you could peek into to always settle this receipt?** Choose all drawers before looking into any of them.

<details>
<summary>The possible repairs and the peeks</summary>

| Contents A through F | Corrected entry | Contents of B and D |
| --- | --- | --- |
| 1, 2, 3, 4, 5, 6 | A+B should be 3 | (2, 4) |
| 1, 3, 2, 4, 5, 6 | C+D should be 6 | (3, 4) |
| 1, 3, 2, 5, 4, 6 | E+F should be 9 | (3, 5) |
| 2, 1, 4, 3, 6, 5 | A+B should be 3 | (1, 3) |

Every single drawer repeats a value across these four explanations, so one peek cannot guarantee an answer. **Two suffice.** B and D have four distinct outcomes. B and E, C and D, and C and E also work.

</details>

## How common is ambiguity?

Change one entry of each of the 720 correct labeled layouts by either +1 or −1. That gives 8,640 changes and 6,096 distinct receipts. Rotations and reflections are counted separately because the drawers have fixed labels.

| Compatible drawer orders | All distinct receipts | Only entries from 3 through 11 |
| ---: | ---: | ---: |
| 1 | 4,272 | 3,792 |
| 2 | 1,344 | 1,296 |
| 3 | 240 | 240 |
| 4 | 240 | 240 |

In **432 receipts**, the bad entry and its correction are certain while the drawer order isn't. Different orders can produce exactly the same corrected pair totals. The total of all entries also fixes whether the correction must be +1 or −1: the repaired receipt counts all 21 tokens twice.

The [verifier](verify.mjs) groups the changes and cross-checks all groups against the alternating-total reconstruction. It checks every one- and two-drawer peek in the bonus.
