# Fold Post

Two couriers carry the same crease-marked letter through different
sorting maps. One set of arrows controls both. If one hits a wall, the
other can still move.

- **A/B** are couriers and **X/Y** are their destinations.
- **H** is the hinge on A's map. Only while A is on it can you fold or
  unfold the map, spending a turn without moving either courier.
- When folded, B reads east as west and west as east. North and south
  still work the same way for both couriers.
- Finish on both destinations **with the map flat**. Both couriers can
  leave their destinations again before the finish.

Run `python -B puzzle.py practice` or `python -B puzzle.py sorting_room`.
Enter N/E/S/W to move, F to fold, U to undo, R to restart, or Q to quit.
Bumping both couriers into walls, or folding off the hinge, spends no
turn. `--solve` reveals a route, and `--steps` replays a command string.

Forward and reverse searches found one shortest route in each map:
five moves for practice and 19 for the sorting room. Practice takes six
moves if you never fold; the sorting room is then unsolvable. Run `python -B -m unittest -q` to reproduce
the checks.


[Open the offline board](play.html). Arrow and fold controls choose a
preview, while Apply preview actually takes the turn. Undo and room
switching keep separate histories.
Open **Text itinerary** above the maps for both current coordinates,
the destinations and hinge, and a description of the last applied move.
Preview text below the arrow buttons describes a proposed move separately.
