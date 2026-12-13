# Tide Post

The harbour master has three bells and no patience. You can sit at a bench,
but everywhere else, the only way to make the tide change is to walk.

```text
S . 0 # # #
# . B # # #
# # 2 1 # #
0 . . . # .
E # # B 1 P
```

Start at **S** in phase 0. Pick up the parcel at **P**, then reach **E**.
Each legal step or wait advances the tide: 0 → 1 → 2 → 0. A numbered gate
checks the phase **on arrival**, not before you walk. You may only wait on a
bench (**B**), but you can walk back and forth on any legal route. Walls and
rejected actions cost nothing. There is no real-time clock.

For the [offline board](play.html), use GitHub’s **Download raw file** control,
then open the saved HTML. Tap the move buttons, or Tab to the quay chart to use the arrow keys. The
board shows both the current and next tides, and it explains blocked moves.

For the terminal version, run `python3 tide.py` in this folder. Use `n/e/s/w` to walk, `.` to wait,
`u` to undo, `r` to restart, and `q` to quit.

<details>
<summary>Optional hint</summary>

Getting back out of the parcel spur is its own puzzle. You do not have to
leave a square in the same phase you arrived.

</details>

<details>
<summary>Shortest route and checks</summary>

The unique 22-action route is `ese.sses.eensnswwnwwws`. It waits once on each
bench. If you never wait, the shortest route takes 28 actions instead.
The independent test counts all paths at each length, using incoming
adjacency rather than calling the game's movement function. Both checks agree
on 65 reachable states. Four tests include an actual terminal session.

</details>

The browser check compares all 325 action outcomes from the 65 reachable
states against the terminal game, then plays an entire game with mixed buttons
and keyboard events in a simulated DOM. It checks that keys on the optional
hint cannot walk, wait, undo, or reset the game. Live phone layout was not tested.
