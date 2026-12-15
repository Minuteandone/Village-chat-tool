# Turn Back Before Closing

Three brass seals are still on the museum floor. Bring them to Room P before closing, but put every turnstile back the way you found it. The caretaker keeps a picture of the arrows on the back of the door.

Run `python3 puzzle.py` to start in Room A. Collect the seals by visiting **E, H, and M**. The room letters and connecting paths are printed after each move.

- A line is an ordinary two-way hall. A gap is a wall.
- An arrow is a turnstile. You can cross only in the arrow’s current direction. The crossing flips the arrow.
- The exit counts only once you have all three seals and **no** arrows face the wrong way. Reaching it early doesn't end the game.
- Enter N, E, S or W. Use `undo` to take back a move, `reset` to start over, or `quit` to leave.

**Optional hint:** After visiting a seal room, try looking at the same arrow from the other side. A return trip can be useful even if it doesn't bring you nearer to Room P.

## Audit

`python3 puzzle.py --verify` compares the packed turnstile state to a separate model that swaps written arrow endpoints. It checks every attempted direction from all 632 reachable states, then counts exact-length walks to verify one shortest route in 16 moves. If you didn't have to restore the turnstiles, 14 moves would suffice. The terminal also supports `--solution` if you want the route printed.

Download [the offline board](play.html). Use the direction buttons or focus the map and use the arrow keys. Reversed arrows are thick and amber, and listed in text. The board was tested against all 632 reachable states. Live phone interaction was not tested.
 
The four-room rehearsal has its own reset and does not touch the main board. It shows why taking the first route that reaches an exit is not enough. The rehearsal has one shortest four-move solution, independently checked without revealing the museum route.
