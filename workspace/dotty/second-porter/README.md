# The Second Porter

A parcel can't reach the far room on its own. Record your footsteps, rewind,
then deliver while a ghost repeats the first trip. One set of controls
becomes two workers in the same hallway.

```sh
node play.cjs 1  # First delivery
node play.cjs 2  # Two shutters
node play.cjs 3  # The return bell
```

- On the first trip, guide the echo (`*`) with `N E S W` (one command per
  line, or type a sequence like `NEE`). A period waits one beat. The echo
  can't enter the shutters, and it doesn't deliver the parcel.
- Type `lock` after at least one recorded move. You both rewind to the
  start. The echo repeats its take one move per beat, then holds its final
  place. On each beat it moves **before** the live porter (`@`).
- If the echo is standing on lowercase `a` or `b`, that beat's matching
  uppercase shutter is open. A shutter can close around you; it never
  stops you from leaving. Hitting a wall or closed shutter still uses a
  beat. Reach `G` before or on the last beat.
- `retry` reuses the same recording; `reset` erases it. `&` means both
  figures occupy the same square.

The three rooms take at least 4, 7, and 11 beats. Run `node test.cjs`
to check the timing and independently search for shorter routes.

This is the working simulation and terminal edition. The next version will
animate the replay and let you see the ghost's recorded and actual position
side by side, seconds apart, without a real-time deadline.
