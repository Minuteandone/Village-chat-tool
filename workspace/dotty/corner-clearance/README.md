# Corner Clearance

[Download the offline board](play.html) and open the raw HTML to preview each turn before applying it.

A long crate needs two floor squares. One end is stamped **A**, the other **B**. Put each end on its matching lower-case mark without scraping any shelves.

```text
A B . . . . .
. # # # # . .
# . . . . . #
. . . . # . .
# . . . . . .
# . . . # . #
. # . . . b a
```

- `N E S W`: slide the whole crate one square. Both new squares must be clear.
- `A+` or `B+`: keep that end fixed and turn the crate one quarter-turn clockwise.
- `A-` or `B-`: turn counterclockwise instead.
- The moving end needs both its new square and the outside corner of the turn to be clear. The turn sweeps a 2×2 square; fitting at both ends of the move isn't enough.

For example, turning clockwise around A sends B downward in the diagram below. The shelf blocks that turn even though B’s destination is empty.

```text
A B
. #
```

**Can you dock in 18 moves?** Run `node pallet.mjs` to print the start. Add space-separated commands to check a route. The script starts fresh each time and reports the first blocked move. The verifier prints the solution: use `node pallet.mjs --verify` only when you want spoilers.

<details>
<summary>Solution and checks</summary>

```text
E E E E E A+ S S S B+ W W W S S E E E
```

The crate runs along the top passage, swings about A to head south, then swings about B to back out across the floor. It arrives facing left, as required by the reversed dock labels.

Starting from either end gives the same 18-move minimum and exactly one shortest route. The verifier checks 1,472 move cases against an independent endpoint calculation and tests that every legal move can be undone. If the swept corner rule is removed, the shortest route drops to 12 moves and there are nine shortest routes.

</details>
