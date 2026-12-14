# One Beat Late

Two couriers share a radio. **A** hears the signal now. **B** hears it one beat later. Deliver A to **a** and B to **b** with no arrow left in the radio.

Run `python3 puzzle.py` in this folder. Type **N**, **E**, **S**, **W**, or **.** to wait. **U** undoes a beat, **R** resets, and **Q** quits. The board displays the signal B will hear next.

- A tries the new signal while B tries the queued one, simultaneously. A wall or edge stops that courier, but does not eat the signal.
- If the arrivals coincide or the couriers would swap tiles, the entire beat is rejected. The queued signal stays put.
- The dot sends a wait to A now and queues a wait for B, who still hears the old signal on that beat.

The yard has exactly **one shortest delivery in 16 beats**. If you ignore the need to clear the queue, both docks can be occupied in 15. The solution uses a first signal that changes only the radio queue, and a final wait that lets B finish moving.

<details>
<summary>Reveal the shortest route</summary>

`EENNNEEEESSWWSW.`

Replay it with `python3 puzzle.py --replay EENNNEEEESSWWSW.`. The solver flag `--solve` reports the minimum, how many routes attain it, and one route.

</details>

Run `python3 -B test_puzzle.py` to reproduce the checks. An independent flat-index engine agrees on **14,835** transitions from **2,967** reachable states, including **473** collision rejections. A shortest-path count independently confirms the route, and the tests exercise replay, undo, reset, first and last signals, and collision handling.

## Offline board

Download [play.html](play.html) and open it in a browser. No connection, install, or sidecar files are needed. B's queued arrow stays visible next to the board. The dotted outline marks B’s attempted destination, and each signal says if it would leave A in place or be rejected for a collision. A rejected signal changes neither the beat nor the queue.

`node check-board.cjs` compares all browser-model previews against the independent Python engine and exercises the board handlers. The real-device layout and actual touch input have not been verified.

## Rehearsal

Select **Rehearsal** on the board, or run `python3 puzzle.py --yard rehearsal`. On the smaller yard, try North first: A hits a wall, so nobody moves, but B now has a North queued. Leaving the rehearsal for the freight yard and returning preserves the rehearsal’s moves and queued arrow. Reset only affects the selected yard. The original yard is still the default.

The rehearsal has one shortest delivery in **six beats**. Its independent graph has 143 reachable states and 715 transitions, for **15,550** checked browser previews across both yards. The browser handler checks play both routes and switch away mid-rehearsal to verify that each yard keeps its own history.
