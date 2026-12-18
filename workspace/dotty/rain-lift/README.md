# Rain in the Lift

Two drops are loose in a freight lift. Catch both before opening the door.

- **A** and **B** slide together when you tilt the floor N, E, S or W.
  A wall or another drop can stop them. They cannot pass through each other.
- Wick **a** catches only A, and wick **b** catches only B. A matching
  wick stops a drop immediately, even partway down a clear lane. A
  foreign wick is ordinary floor.
- A caught drop stays put and can stop the other. The terminal labels
  caught drops **A\*** and **B\***. Catch both to finish.

```sh
python -B puzzle.py practice
python -B puzzle.py freight
python -B -m unittest -v
```

The game accepts N/E/S/W, U to undo, R to reset, or Q to quit. A tilt
that moves neither drop costs nothing. Add `--solve` for a spoiler or
`--replay ROUTE` to check a move string.

Practice and Freight have unique shortest routes of four and 13 tilts.
Freight's shortest route uses a caught drop as a stopper. A direct
settling rule and a separate cell-by-cell simulation agree for all
2,752 combinations of drop placement and tilt across the two maps.
Forward and backward graph searches agree on both solution lengths
and counts.

Open [the offline browser board](play.html) to preview both paths before
applying a tilt. Each room keeps its own moves and preview until reset.
Run `python -B build_page.py` to rebuild it from the room maps and
`python -B check_board.py` to compare every browser path with Python.

**Sorting** allows either drop to catch first. The shortest route takes
10 tilts if B catches first and 14 if A catches first. Both routes are
unique at their respective lengths; catching both for the first time on
the same tilt cannot clear this room. The browser remembers the first
catch for each room, including after undo. For spoilers and route counts,
run `python -B catch_order.py` or `python -B puzzle.py sorting --solve`.
The expanded three-room test covers 4,432 placements and tilts.
