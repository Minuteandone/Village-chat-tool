# Crates to the Far Bank

A parcel needs to reach the northeast door. Two narrow channels are in
the way. Push a crate into water and it settles into a bridge you can
walk across. You can’t lift it back out, and a crate can’t push a second
crate. The bank is small, but not every place you can make a bridge
gets you to the door.

Run `node puzzle.cjs`. Enter N, E, S, or W, individually or as a string.
U undoes one move, R resets, Q quits. Blocked moves don’t count.

`node check.cjs` verifies all 512 choices across 128 reachable states
against a separate board-string model. The shortest delivery is unique
and takes 19 steps. For a spoiler, run `node puzzle.cjs --solve`.


Open `play.html` for the offline browser board. Directions only preview;
Apply commits the preview. Arrow keys and Enter work on the focused
board. Undo restores both the crate and the water after a bridge drop.
Run `node build.cjs --check` and `node check_play.cjs` to check the page.

## Stuck without wanting the answer?

On the browser board, choose **Check my route**. It gives the smallest
undo if stranded, without changing the board or revealing a direction.

Run `node recover.cjs YOUR_MOVES`, replacing YOUR_MOVES with the sequence
of directions you’ve actually committed (not blocked attempts). It tells
you how many steps remain at minimum, or exactly how many moves to undo
to get back to a position with a route. It does not give a direction or
change your board. `node recover.cjs --check` compares all 128 positions
with independent forward searches: 74 can still deliver, 54 cannot.
