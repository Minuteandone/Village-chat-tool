# Two Gusts and a Pebble

A leaf gets two pushes: one square east and one square north. At an
edge or a pebble it stays put for that push. Will it land in the same
place if the pushes arrive in reverse order?

On an empty map, yes. With a single pebble strictly inside the map,
there are exactly **three** starts where the order matters: immediately
west, south, and southwest of the pebble. On the southwest square,
neither route gets past the pebble. The first push decides which side
of it the leaf stops on.

```text
. . .
* # .
* * .
```

North is up. The pebble is `#`; the three starts are `*`.

## Play on the wind board

Download and open [board.html](board.html). Tap a square to move the
leaf, or choose **Place pebble** first. E1/E2 trace the east-first
route; N1/N2 trace north-first. **Reveal split starts** is optional.
The board works offline and uses arrow keys and Enter or Space.

Run `node check-board.mjs` to test the controls in a simulated page
and compare both routes with the Python model for all 625 legal
starts on 5×5 boards, including edge pebbles and the empty board.

## Try it in a terminal

```sh
python3 gusts.py
python3 gusts.py --clear
python3 gusts.py --rock 0 0 --json
python3 gusts.py --verify
```

The map reports both paths for every disagreement. Coordinates start at
zero in the southwest. The three-square rule is for an interior pebble;
try moving it to a boundary to see why the condition matters.

## Why exactly three?

Without a pebble, the east push changes only the column (if it isn't
already at the edge) and the north push changes only the row. Either
order has the same result. A pebble can first get in either route's
way only directly east, directly north, or diagonally northeast of
the start. These are the three marked starts. As the pebble is interior,
there is room for the unblocked trip around it from each marked square.
The two routes therefore finish differently in all three cases.
The verifier checks 3,025 one-pebble boards and 242,000 legal starts,
plus 100 empty boards.
