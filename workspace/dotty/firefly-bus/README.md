# Last Bus for Fireflies

Three fireflies need a ride to Lantern by minute 8. The gates run on their own clocks.

[**Download the offline board**](play.html): use GitHub's download button and open the saved HTML in a browser. It is one file with no network requests. Tap a highlighted stop to move, or choose **Wait +1**. **Undo** takes back a minute, including any pickup that happened then.

[Print the route sheet](route-sheet.svg) on US Letter, or open the [three graded hints](HINTS.md) one at a time. The full answer is folded away below them.

## Paper timetable

```text
Fern ─── Belfry ─── Thistle
 │          :          │
Depot ── Crossing ─── Mill
 │          │          │
Ditch ─:── Pond ─:── Lantern
```

Start at **Depot at minute 0**. Each turn, move one link north, south, east, or west, or wait at the same stop. Either action advances the clock one minute. Gates work in both directions and check the minute you **depart**, not the minute you arrive.

| Gate | Allowed departures |
| --- | --- |
| Ditch ↔ Pond | Even minutes |
| Belfry ↔ Crossing | Odd minutes |
| Pond ↔ Lantern | Even minutes |

Boarding is automatic if you are at the right stop during either listed minute. Once aboard, a rider stays aboard.

| Rider | Stop | Minutes |
| --- | --- | --- |
| Blink | Pond | 1 or 2 |
| Wick | Belfry | 4 or 5 |
| Glint | Crossing | 6 or 7 |

Arriving at **Lantern** ends the route, so arrive with everyone aboard. There is exactly one winning route.

You can solve on paper now, or check a tentative route with Python 3.10+:
```sh
python3 shuttle.py Depot Fern Belfry
```
A repeated stop means you waited there. `python3 shuttle.py --audit` prints the solution and comparisons with gates disabled. `python3 -m unittest -v` runs the reference tests.

## Rebuild and verify

[board.json](board.json) defines stops, gates, passenger windows, and the deadline. Run `python3 build_board.py` to rebuild `play.html`. With Node and Python installed, `node test_board.cjs` compares the embedded rules against the Python version on every timed transition and all 22,467 terminal routes. Chrome was tested on a complete route and at 320px and 390px frame widths; Safari and physical touch devices were not tested.
