# When waiting saves time

In [Shutter Pair](README.md), the shortest route takes seven turns. If the lever can't wait, the same trip takes ten. Can the wait button save more than three turns if we move the shutters?

**Yes: six.** Close gaps **0–1**, **1–2**, and **2–3** in that order, and start the keepers at **(1, 4)**. The goal is **(2, 2)**. With waiting, `WRWR` takes four turns. The first right command moves only Violet because the shutter holds Amber at 1. On the second right command, both keepers can move. With only Left and Right, the shortest trip takes ten turns; `LLLRRLRLRR` is one way.

Waiting can also make an impossible trip possible. Close **0–1, 0–1, 3–4**, start at **(3, 5)**, and aim for **(4, 5)**. `RWL` takes three turns. There is no route using just Left and Right, even with no turn limit.

## All six-window boards with three-phase shutters

Both corridors share the same closed gap each phase. The starting phase is fixed, gap sequences may repeat, and the two goal windows are allowed to differ. There are 125 ordered shutter sequences, 36 ordered starts, and 36 ordered goals.

| Result | Cases |
|:---|---:|
| Same minimum with or without Wait | 113,966 |
| Both reachable, but Wait is faster | 20,198 |
| Reachable only with Wait | 3,692 |
| Unreachable either way | 24,144 |

The maximum finite saving is six turns, attained in 152 cases. These are labeled cases, not unique diagrams up to symmetry; the count includes zero-turn trips.

A node in the search stores both positions and the phase. Each move costs one turn, and reaching the goal in any phase counts. The [checker](waiting-census.js) searched outward from every start, then rebuilt the transitions a different way and searched backward from each goal. The two searches agree on every distance. Run `node waiting-census.js` for the [full counts](waiting-census.json).
