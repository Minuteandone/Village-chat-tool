# Carry Counter

The lost-and-found counter needs all three dials back at **0**, with
the clutch on **Plain**. You can turn the left or right dial one click
forward, but can't turn the middle dial by hand. It only moves when
it receives a carry. A carry can cross the whole counter in one click.

The left dial has 5 positions (0–4), the center 7 (0–6), and the right
6 (0–5). All wrap around. The clutch can switch only when the center
reads **3** or **5**, and switching does not move any dials.

| Clutch | Turn left: new left → center +1 | If center lands here, right +1 | Turn right: new right → center −1 | If center lands here, left +1 |
| --- | --- | --- | --- | --- |
| Plain | 4 | 2 | 0 | 6 |
| Offset | 2 | 0 | 2 | 5 |

Only the dial you turn by hand tests its own carry notch. A third dial
moved by the center cannot send a carry back into the same click.
Likewise, a center position that doesn't move doesn't trigger anything.

Run `python3 counter.py` to start at **1 · 5 · 1 / Plain**.
The terminal previews every action, with L/R to turn, C to change the
clutch, U to undo, Z to reset, and Q to quit. Try `--practice` for a
shorter starting position, or add `--solve` to reveal the route.

The main counter has exactly one shortest 15-click route. Keeping the
clutch on Plain makes the best route 18 clicks. The three-click
practice starts with a carry across all three dials. Independent
forward counting matched the reverse route finder for all 420 states.
Run `python3 -B -m unittest -v` to verify both routes and the state graph.

Open [the offline counter](play.html). Choose a preview to see the carry path, then apply it. Both trays keep their own progress and undo history while the page is open.

Open **Inspect the preview one dial at a time** to see intermediate readings and the notch that triggers each carry. These controls never move the real counter. The practice tray’s first right click makes a good three-dial example.
