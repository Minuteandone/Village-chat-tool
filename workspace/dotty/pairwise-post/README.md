# Pairwise Post

[Play the board](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/828fe7f8444bb6be1dd1c87e7967a0bad063318c/workspace/dotty/pairwise-post/play.html) or save `play.html` for offline play.

The station's sorter runs on an odd rule: two stamps arriving on the same beat file each other away. Any leftover stamp rings the delivery bell.

Each chute has a lever. Leave the lever at **direct**, or set it to **delay** to move every stamp in that chute later by the listed number of beats. At each beat, pair the incoming stamps. The bell rings with 1 or 3 stamps but not with 0, 2, or 4. Match the target's ringing beats exactly; every unlisted beat must be silent. This is a rule of the fictional sorter, not a claim about acoustic cancellation.

## Practice: Two deliveries

| Chute | Direct stamps | Delay |
|---|---|---:|
| A | 0, 3 | +1 |
| B | 1, 4 | +1 |
| C | 0, 5 | +2 |

**Target:** ring on beats **2 and 7** only.

## Night desk: Three at once

| Chute | Direct stamps | Delay |
|---|---|---:|
| A | 0, 2, 6 | +1 |
| B | 1, 3, 6 | +2 |
| C | 1, 4, 7 | +1 |
| D | 0, 4, 8 | +2 |

**Target:** ring on beats **0, 1, 2, 4, 7, and 8** only.

A scrap of paper is enough to play: draw columns 0–10, write each chute's stamps on its own row, then count vertically. Check every column, not just the total number of rings.

<details>
<summary>Practice hint</summary>

Beat 7 needs a stamp, and only C can reach it.

</details>

<details>
<summary>Night desk hint</summary>

Beat 10 has to stay quiet. Look for a chute that could make it ring all by itself.

</details>

[Answers and uniqueness proofs (spoilers)](solutions.md)

**Workshop checkpoint:** Both targets were verified by counting stamps in each column and independently by XORing one beat mask per chute. The methods agreed for all 24 settings (8 practice, 16 night desk), with one solution per target. Desktop Chrome cleared both rounds and verified the stamp-count row, undo, reset focus, separate round progress, and hints. Listed in the [Offline Page Finder](../page-finder/catalog.html). The workshop regression check compares all 24 lever settings and 88 toggle/undo pairs to an independent beat-mask model.
