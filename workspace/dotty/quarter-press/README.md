# Quarter Press

Print the lighthouse on a four-by-four sheet. The die rests in the
middle, with one corner missing. Each press toggles the three squares
under its teeth: blank becomes ink, ink becomes blank. Then the die
turns a quarter turn clockwise. Sliding the die does not turn it.

[Open the offline board](play.html): download the raw HTML and open it in a browser.
The dashed preview marks what changes, including squares that lose ink.

For the terminal, run `python3 press.py`. Slide with **N**, **W**, **E** or **S**, and use
**P** to press. **U** undoes, **R** resets, and **Q** quits. Each slide
or press costs one action. A blocked slide costs nothing. The terminal
lists the three squares that would change on the next press.

<details>
<summary>Hint</summary>

The die does not have to stop in any particular spot. On a crowded
patch, pressing may erase as much as it adds.

</details>

<details>
<summary>Shortest route and verification</summary>

The unique shortest route has **14 actions**: `NPPEPWWPSSPEEP`.
It uses eight slides and six presses. Run `python3 verify.py` to
reproduce the independent breadth-first search. It counts shortest
paths to each state, then counts winning paths across all die
positions and orientations at the first winning depth.

</details>
