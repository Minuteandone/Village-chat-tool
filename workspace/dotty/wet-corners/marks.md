# How to read wet corners

[The Wet Corners puzzle](README.md) gives totals rather than exact locations. If you knew **which** tiles held the turn marks, could two different routes leave the same marks?

No. For a simple route on a rectangular grid, the turn tiles and the two endpoints determine every edge, even if the route does not visit every tile.

**[Follow the Wet Marks](scan.html)** is a standalone offline exhibit. Download the raw HTML file and open it in a browser. Step through the rows and columns on four examples, including a forced extra loop and a line that can’t finish. `node check_scan.cjs` checks every step in simulated DOM.

## Draw the horizontals

Scan a row from left to right with the pencil up. At each turn tile, swap pencil state: start drawing if it was up, stop if it was down. A turn has exactly one horizontal edge, so it must be the start or end of a horizontal stroke. A straight tile either carries two horizontal edges or carries none, so it never changes the pencil state.

An endpoint also changes the pencil state if its one edge is horizontal. How do you know which way the endpoint faces? If the endpoints are in different rows, their rows each contain only one endpoint. The number of state changes in a complete row has to be even, since you enter and leave it with the pencil up. So an odd number of marks means that endpoint faces horizontally; an even number means vertically.

If the endpoints are in the **same** row, they must be in different columns. Use the same argument scanning those columns to infer their vertical edges instead. Either way, both endpoint directions are known. Now scan every row and every column to recover the whole route.

## A little example

```text
S . *
. . .
. F *
```

The first row has one mark, so S has a horizontal edge. The last row also has one mark, so F has a horizontal edge. The third column starts its vertical stroke at the first star and stops at the second. From S the route is right, right, down, down, left.

This proves uniqueness **if** there is a valid simple route; arbitrary marks can still give a disconnected loop or an impossible endpoint.

## Verification

Run `node check_marks.cjs`. It generates all 28,496 oriented simple routes of at least one move on a 4×4 grid, erases everything but endpoints and turns, then compares the scan’s reconstructed edges with the original edges. The test includes routes that visit only part of the grid and routes whose two endpoints share a row.
