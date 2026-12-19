# One-way trades

This is a spoiler note for [Match, Trade, Turn](README.md). A trade that locks its immediate reverse is not necessarily a dead end. Some can be reversed by a detour; others permanently close off the target unless you use Undo or Reset.

| Rail | Positions reachable from start | Positions that can still reach the target | Shortest route into a trap |
| --- | ---: | ---: | ---: |
| Practice | 24 | 24 | None |
| Closing | 160 | 144 | 8 moves |

| Shortest legal detour back to the previous position | Practice trades | Closing trades |
| --- | ---: | ---: |
| 5 moves | 6 | 88 |
| 7 moves | 6 | 24 |
| 9 moves | 0 | 8 |
| 11 moves | 0 | 8 |
| 13 moves | 0 | 8 |
| No legal return | 0 | 16 |

The second table counts only trades whose immediate reverse is locked. Each count is for a distinct starting position and trade, not for histories. Undo and Reset are interface controls, not rail moves.

## A tempting way to close the rail

| Move | Rail afterward |
| --- | --- |
| Start | `1C 2A 3C 4A 5B` |
| Turn left end | `1A 2A 3C 4A 5B` |
| Trade 1–2 | `2C 1C 3C 4A 5B` |
| Trade 2–3 | `2C 3B 1A 4A 5B` |
| Trade 3–4 | `2C 3B 4B 1C 5B` |
| Trade 2–3 | `2C 4A 3C 1C 5B` |
| Trade 3–4 | `2C 4A 1A 3B 5B` |
| Trade 2–3 | `2C 1C 4B 3B 5B` |
| Trade 4–5 | `2C 1C 4B 5A 3C` |

Trade numbers here name **slots**, not labels. The last trade freezes the middle pair **4B 5A**. Neither is on an end, so neither can turn on its own. They can't trade with each other because B differs from A. On their left, labels 1 and 2 only show A or C, so they can never match 4B. On their right, label 3 only shows B or C, so it can never match 5A. You can still move the end labels, but the target requires separating the frozen pair.

The other trap has the same structure facing the other way: `3 · 4A · 5B · {1,2}`. Each trap contains eight positions and has no legal exit. Undo the final trade in the example and the target is reachable again.

**Verification.** One enumeration followed legal moves from the starting rows and searched backward from the targets. A separate enumeration generated every order and face assignment (48 practice boards and 3,840 closing boards), built the legal edges, then compared layers forward from start and backward from target. Both agreed on the counts and eight-move minimum. The browser page is unchanged.
