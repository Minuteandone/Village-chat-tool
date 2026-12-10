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

The next step is a small touch/key map to let a leaf take both routes
without having to read coordinates.
