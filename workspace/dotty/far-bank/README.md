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

Next: an offline browser board that distinguishes a walking step,
a crate push, and placing a bridge before committing the move.
