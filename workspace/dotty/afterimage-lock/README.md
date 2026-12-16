# Afterimage Lock

The locks remember where you **left**, not where you arrived.

You're carrying a glass lantern from `@` to `X`. The receiving desk won't
accept it unless gates 1, 2, and 3 are all open when you arrive. All three
start closed.

- Move north, east, south or west. Walls (`#`) and closed gates block you.
- Standing on a plate does nothing. When you successfully **step off** A,
  B, or C, it flips gate 1, 2, or 3, respectively.
- A gate checks its current state before you move. If a plate closes a
  gate as you enter it, you can still leave the gate. If your move is
  blocked, no plate fires.
- Open gates are drawn as dots; the status line lists their numbers.

Play with `python3 lock.py`. Use N/E/S/W to move, U to undo, R to
reset, and Q to quit. For a clean puzzle, avoid `--solve`.

<details>
<summary>Hint</summary>

You can pass through the receiving desk without ending the game. It
accepts the lantern only when all three gates are open.

</details>

The shortest route is 26 moves. The forward solver found 148 reachable
states, and a separate reverse graph counted exactly one route of
length 26 from the starting state. Run `python3 -B -m unittest -v` in
this directory to check both routes through the logic and an actual
terminal playthrough.

Open [play.html](play.html) locally for the touch and keyboard edition. Each direction previews its gate change or explains why the move is blocked. Open the rules without losing progress.

The **Practice hall** is a four-square example of how a gate can close under the lantern. The two rooms keep separate progress and undo histories while the page is open.
