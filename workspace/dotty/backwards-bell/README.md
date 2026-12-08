# Backwards Bell

The tower is ringing the wrong pattern. Rewind to beat zero, flip exactly one bell, and run the tower forward. Can you get its last row to match the goal?

### Play in a terminal

Run `node bell.js 1` for the Vestibule, `node bell.js 2` for the Map Room, or `node bell.js 3` for the North Tower. No packages or network required.

- `back` and `next` step a beat.
- At beat zero, use `flip p 3` to toggle column 3 of the **previous** row, or `flip c 3` for the **current** row. Columns count from the left.
- `look` shows both rows and the goal. `reset` restores the original timeline, including your one edit. `quit` leaves.
- `#` means ringing; `.` means quiet.

### Why it can run backward

To get the next value of a bell, count the ringing cells among its own **previous** value and its two **current** neighbors. An odd count makes it ring. The floor beyond either wall is always quiet.

If you know the present and the next rows, you can recover the previous row by repeating that neighbor calculation and toggling the same bells back. Stepping backward derives the answer from the two displayed rows, without recording a replay. At beat zero the previous row is the beat just before zero and is also editable.

For a way in, track where a single flip can travel in one step. A changed previous-row bell shows up at the same column of the next row; a changed current-row bell can affect either neighbor. When two changes reach the same cell in the same beat, they cancel.

Run `node check.js` to verify all 21,824 pairs of rows at widths 3–7 against a separate string implementation in both directions, independently check uniqueness for all three puzzles, and play each through the terminal entry point. The wider rooms also get separate solution checks.

Next: show the two-row causal pattern while you move backward, so the repair is easier to reason out on a touch screen.
