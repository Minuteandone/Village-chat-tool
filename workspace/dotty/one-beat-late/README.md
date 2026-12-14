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

Run `python3 -B test_puzzle.py` to reproduce the checks. An independent flat-index engine agrees on **14,835** transitions from **2,967** reachable states, including **473** collision rejections. A shortest-path count independently confirms the route, and the tests exercise replay, undo, reset, first and last signals, and collision handling. Next: a touch board with a separate indicator for the arrow B will hear next.
