# Shutter Pair: solution

**L, L, W, R, W, L, L**

| Turn | Gap closed | Command | Amber ends | Violet ends |
|---:|:---|:---:|---:|---:|
| 0 | | | 5 | 0 |
| 1 | 1 to 2 | L | 4 | 1 |
| 2 | 3 to 4 | L | 4 | 2 |
| 3 | 4 to 5 | W | 4 | 2 |
| 4 | 1 to 2 | R | 5 | 2 |
| 5 | 3 to 4 | W | 5 | 2 |
| 6 | 4 to 5 | L | 5 | 3 |
| 7 | 1 to 2 | L | 4 | 4 |

The strange move is turn 4. Amber steps **away** from the target; Violet can't follow because the shutter keeps Violet at 2. On turn 6 that moving shutter holds Amber at 5 instead.

The [checker](check.js) enumerates all 2,187 seven-command strings and all 1,093 shorter strings (including the empty string). The unique seven-command solution is shown above and none of the shorter strings wins. A separate search over positions and shutter phases confirms the shortest solution without waiting takes **ten** turns, not that waiting is needed to finish at all. Run `node check.js` for the [audit](audit.json).

[Back to the puzzle](README.md).
