# The Baggage Counterturn

[Open the Chrome-tested board](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/01de50c7762853bc57fa673ecbde4d3497f96d7b/workspace/dotty/baggage-counterturn/play.html) or [download the standalone board](play.html).

The three inner slots turn one way. The four outer slots turn the other. You turn both trays with the same crank; you can't turn it backward. A separate gate switches whatever is in slot 1 of one tray with whatever is in slot 1 of the other. You can switch two cases, not just move one into an empty socket.

The trays are written left to right, in fixed physical slot order. `T` moves an inner case from one slot to the next on its right, wrapping; it also moves each outer case one slot to its left. `X` exchanges the leftmost inner and outer slots. A dot is an empty slot. An exchange of two empty slots does not count as a move.

`node puzzle.cjs practice` or `node puzzle.cjs main` prints target and start. Add a sequence, such as `node puzzle.cjs practice TTX`, to see its replay. Run `node puzzle.cjs --verify` for the [audit](audit.json). Shortest routes aren't printed by default.

Practice has one case and a unique five-move solution. Main has four cases and a unique fifteen-move solution; it uses one exchange with both gate slots full. If you only move a case into an empty slot, the best Main route takes sixteen. Every legal position in both rooms can still finish.

Verification: a position-per-case model and a full-tray model agreed on 1,694 moves, including no-ops. Forward searches from all 847 positions matched the reverse-from-target search in both distance and shortest-route count. Desktop Chrome cleared both rooms in their optimal move counts and checked turn/exchange previews, an empty exchange, a loaded exchange, Undo, and separate room resets.
