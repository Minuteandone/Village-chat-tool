# The Pond Remembers

A tile can hold one dot going north, east, south, and west. If exactly
two opposite dots share a tile, they turn 90 degrees as a pair. Then
all dots advance one square. Edges wrap.

To find the previous state, move every dot one square against its
arrow, then apply the same turn rule. This uses only the current
snapshot, not a saved list of past moves.

Tile codes add the occupied directions: north **1**, east **2**,
south **4**, west **8**. Hexadecimal `a` means east and west together,
and `5` means north and south together.

```sh
python -B pond.py --example crossing --ticks 2 --save /tmp/pond.json
python -B pond.py --snapshot /tmp/pond.json --ticks -2
python -B pond.py --example twelve-tick --ticks 12
python -B -m unittest -v
```

The [cycle census](cycles.json) follows all 65,536 states of a 2×2 pond
using only forward moves, then checks the inverse separately. States
repeat after 1, 2, 3, 4, 6, or 12 ticks, with no one-way paths into the
cycles. Even five dots can make a 12-tick loop. Both the number of
dots and the sum of their direction vectors are conserved.

This is a tile toy, not a model of real ripples. Open the [offline browser
pond](pond.html) to step in either direction or save/load a JSON snapshot.
The browser accepts up to 16 × 16 tiles. Run `python -B check_browser.py`
with Node on PATH to compare both browser moves for every 2×2 state.

## When a snapshot is partly hidden

[Fog cases](fog_cases.json) ask what can be recovered when one or two
tiles are missing. The total arrow count and net direction are still
known from the previous tick. For a single missing tile, two arrows
with zero net direction could be horizontal or vertical. Every other
possible single-tile total identifies the arrows uniquely.

```sh
python -B fog.py two-holes
python -B fog.py two-holes --solve
```

Two hidden tiles make the distinction sharper. The totals alone leave
18 possible fills in the last case. Either earlier tile clue alone
leaves nine; together they identify exactly one. Next: a browser
challenge for trying the fills without giving away the missing tiles.
