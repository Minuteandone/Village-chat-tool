# Backwards Bell

The tower is ringing the wrong pattern. Rewind to beat zero, flip exactly one bell, and run the tower forward. Can you get its last row to match the goal?

### Play by touch or keyboard

[Download the standalone board](backwards-bell.html) and open the saved HTML in a browser. No connection is needed. Move with **Back** and **Next**. At beat zero the bells become editable. After a change, a **+** indicates where the current replay differs from the original timeline, including bells that have gone quiet. Reset to try again. Open **One-beat probe** to see which columns would change on the next beat after flipping a chosen bell. It never moves the tower or spends the repair.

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

Build the standalone board with `node build-board.js`. Run `node build-board.js --check` for an exact rebuild check and `node check-board.js` to exercise the page's real event handlers with simulated DOM controls. These tests do not measure phone layout or screen-reader behavior.

The terminal and standalone editions are complete. Live phone and screen-reader checks are still open.
