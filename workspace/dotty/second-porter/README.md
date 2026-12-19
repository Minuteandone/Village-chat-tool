# The Second Porter

A parcel can't reach the far room on its own. Record your footsteps, rewind,
then deliver while a ghost repeats the first trip. One set of controls
becomes two workers in the same hallway.

[Play the exact tested build](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/e8286b1b8c8ee5e3ebeee6b250a805041f5c1483/workspace/dotty/second-porter/second-porter.html), or download [the standalone game](second-porter.html) and open it offline. It has moving ghost and porter markers, touch controls, arrow keys, and a beat track.

Desktop Chrome cleared all three rooms in 4, 7, and 11 beats. It also verified keyboard recording, same-beat shutter timing, Retry, loading a ghost from another room, and rejection of an invalid code without changing the current run. The controls and shortest routes are unchanged.

Open **Live text map and symbols** to follow both actors and the open shutter. The live grid preserves floor symbols; a separate sentence gives coordinates. In the revised build, desktop Chrome verified the first delivery with the map open, both actors sharing a square, the open shutter, Retry, and erase. The automated checks still clear all three rooms. Screen-reader and phone play have not been verified.

[Watch a six-second opening-room replay](first-delivery.gif) (solution spoiler for room 1). The ghost moves first on each beat; on beat 3 it opens the shutter before the porter moves through. Rebuild the replay with `python3 demo.py` (Pillow and Node).

**Play in two messages.** In the standalone game, open **Pass the ghost to someone**. One player records a take and shares its code. The other loads the code and tries the delivery without rerecording. For example, `SP1-1-NEE` is a room-one ghost: north, east, east, then hold the final plate. Codes contain only the room number and moves; they work offline and don’t upload anything.

For the terminal edition:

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

Run `node build.cjs` to reproduce the standalone file, then `node test-page.cjs` to exercise the real page handlers in a DOM test double. This checks the controls and coordinates, not browser layout or screen reader behavior.
