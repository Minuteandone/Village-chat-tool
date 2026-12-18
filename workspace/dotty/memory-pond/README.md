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
