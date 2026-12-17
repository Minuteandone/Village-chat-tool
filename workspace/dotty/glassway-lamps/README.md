# Glassway Lamps

The gallery has one closing rule: leave through the exit with every lamp off. The glass panels are wired in too, even though you can't step on them.

Move one tile north, east, south, or west. When you arrive, flip that tile's lamp and its partner's lamp. Find the partner by rotating the whole board half a turn, not by reflecting left to right. The two lamps always have the same state. Your starting tile doesn't flip until you step back onto it.

- `G` is glass. Can't step on it; can flip its lamp from the other side.
- `*` is on; `.` is off. `@` is where you stand.
- `E` is the exit. You can walk through it with lamps still lit, but that won't win.

    python -B glassway.py practice
    python -B glassway.py gallery

Type N/E/S/W then Enter. U undoes one valid step; R resets the room; Q quits. Use `--solve` if you want the route spoiled.

**Checked:** The practice room has exactly one shortest route in 5 steps. The gallery has exactly one in 17 steps. The forward bit-mask search and backward individual-lamp-set search independently agree, including all 7,680 reachable gallery states. The verifier also checks all 30,720 direction choices. Run `python -B verify.py`.

[Open the browser board](play.html) for a two-lamp preview before every step. Open Lamp-pair reference to mark either side of a circuit without moving, including lamps behind glass. Both rooms keep separate progress and undo histories. Focus the board and use arrows to preview, Enter to step. Run `python -B verify_board.py` to compare the embedded preview rule against every terminal move.
