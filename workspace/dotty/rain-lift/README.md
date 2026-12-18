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

Next: an offline board that previews both sliding paths and marks
where each drop catches or stops.
