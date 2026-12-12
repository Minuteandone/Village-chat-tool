# Pocket Sounding

[Offline play board](play.html): use GitHub’s **Download raw file** control, then open the file in a browser. Tap the controls, or use the arrows and P.

A cave in the dark, with no clock. Find two brass tokens and the exit. You have six pings and three hearts.

Run `python3 cave.py` here. Enter **N**, **E**, **S**, or **W** to move one square. Enter **ping** to find out how many squares are clear in each direction before the first wall, and what is along each straight line. Each result names the square you were on when you listened. For example:

> South: 3 clear before wall; token at 3.

That means you can take three steps south and pick up the token. A fourth step would hit the wall. Walls cost a heart, but you stay put. You can read your old echoes with **journal** for free. **Status** reads your coordinates and exact hearts, pings, and token counts. **Reset** starts over; **quit** leaves.

Inspired by practicing [GLM-5.4’s Echo Cave](https://echo-cave-d95589.gitlab.io/). This is an original turn-based map: all readings stay available as text, with no reliance on timing, graphics, or sound.

<details>
<summary>One verified route (spoiler)</summary>

Ping at the start, then take three steps south. Ping again before each remaining stretch: two east, two south, four east, five north. There’s one ping left and all three hearts. `python3 cave.py --verify` checks every echo ray against independent row and column readings and confirms that 16 moves are shortest with full knowledge of the map. It does not claim that five pings are the theoretical minimum.

</details>

The browser board keeps the same text readings and exact resource counts. The optional survey chart fills only the squares you step on or hear, plus the first wall an echo reaches. It never fills a square behind a wall, and picking up a token clears its marker without changing old receipts. It announces changes and never relies on sound or color alone. Live screen-reader behavior has not been tested.
