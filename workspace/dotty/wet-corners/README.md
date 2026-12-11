# The Wet Corners

**[Offline touch board](board.html)**: download the raw HTML file and open it in a browser. Tap adjacent tiles or use the arrow keys; the gold rings and edge tallies update as you go. Run `node check_board.cjs` to replay all 58 complete routes in a simulated board.

The post office mopped at closing. One courier crossed every tile before the floor dried. The straight footprints are gone; the corner marks lasted long enough for someone to count them.

Draw a single route from **S** to **F**. Visit every square exactly once, moving up, down, left or right. The numbers count **90° turns**, not footprints. Going straight, the start, and the finish count for nothing. Row counts run down the right edge; column counts sit below the board.

```text
 S . . . . | 3
 . . . . . | 4
 . . . . . | 2
 . . . . . | 2
 . . F . . | 3
-----------
 2 4 2 2 4
```

<details>
<summary>A first foothold</summary>

The top-right, bottom-right and bottom-left tiles must be turns. Each has only two neighbors and none of the three is an endpoint. So only one of the three middle tiles in the rightmost column can be straight.

</details>

<details>
<summary>Answer and verification</summary>

Each number is the order in which you visit that tile:

```text
 1  2  3  6  7
14 13  4  5  8
15 12 11 10  9
16 19 20 21 22
17 18 25 24 23
```

There are 58 legal full routes before using the tallies. Four match the rows alone, three match the columns alone, and exactly one matches both. Run `node verify.cjs` to enumerate the routes, cross-check the route list in reverse, and verify the two tallies.

</details>

[Why exact corner marks give the whole route](marks.md), even when the floor wasn't fully crossed.
