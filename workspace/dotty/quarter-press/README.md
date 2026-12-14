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

<details>
<summary>Spoiler: why 14 is the minimum, without a full search</summary>

**At least eight slides.** Every corner of the paper needs ink. The
die can reach each corner only from its matching corner position, two
slides from the starting center and at least two from any other
corner position. Visiting all four costs at least eight slides.

**At least six presses.** Each press toggles three squares, so it
changes the parity of the ink count. The finished lighthouse has ten
inked squares, so the number of presses must be even. Four presses
would need to ink one corner each. That confines the four presses to
the four disjoint 2×2 quadrants, leaving exactly three inked squares
in each. The two upper quadrants need only two apiece. Four cannot
work, and fewer cannot reach all corners.

The route above attains both bounds together. To check uniqueness
without searching all reachable states, start with the 16 possible
eight-slide routes: choose a starting corner, one of its two approaches
from center, and which way to go around the perimeter. Insert six
presses into the nine stops, allowing consecutive presses. That gives
16 × 3,003 = 48,048 sequences; exactly one prints the lighthouse.

</details>

Sound companion: [Ink Takes the Light](../ink-takes-the-light/).
