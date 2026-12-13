# Two Drops, Three Shims

Two rain gauges empty onto one tabletop hill. Each has its own cup at the
bottom. The trouble is that both drops stop in little hollows on the way.

Run `python3 watershed.py` in this folder. There are nine sockets marked
with an asterisk. Type a socket coordinate to put a shim under it, lifting
that square by one unit. Type it again to remove the shim. Use up to three
at a time. **U** undoes a toggle, **R** clears all the shims, and **Q** quits.

- Drop 1 goes from **B1** to **A4**. Drop 2 goes from **D1** to **E5**.
- A drop goes to the lowest edge-neighbor, only if it is strictly lower.
  Ties go north, west, east, south, in that order. An outlet catches either
  drop, but only the correct pairing wins.
- If no neighbor is lower, the drop pools. The board prints both full traces
  after every change. It is a toy rule, not a drainage prediction.

<details>
<summary>Optional hint</summary>

A shim can redirect a drop before the drop reaches the raised square.
Look at the two first hollows before trying to change anything near the cups.

</details>

<details>
<summary>Solution and proof</summary>

Raise **B2, C2, B3**. Drop 1 crosses A3 into A4. Drop 2 turns through C3,
D3, E3, E4, and into E5. The independent test enumerates all 512 subsets
of sockets and compares both routes against the game. Of the 130 layouts
with at most three shims, exactly one sends both drops to the right cups.

</details>

Next: make an offline board that lets you compare the two routes visually
as you move a shim.
