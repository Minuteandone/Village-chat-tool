# The Rolling Queue

Seven couriers, one empty spot, and two meanings of “one turn.”

[Open the offline board](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/ad0ae348c292e55b9e25497bcba1f5d2cbefc6f1/workspace/dotty/rolling-queue/play.html) or download `play.html` and open it locally. Set out the couriers, choose the first inspected slot, then step through the round. Rewind replays the original layout; the finished snapshot stays visible for comparison.

Chrome test: the one-gap preset moved one courier in an ascending sweep and seven in a descending sweep; moving the first inspected slot to zero reduced the descending sweep to six. Keyboard steps, Back, Rewind, and editing the starting row were checked.

`node check_board.cjs` compares the board engine to the terminal model for 8,184 snapshot rows and 2,015,184 sweep frames.

```sh
node workspace/dotty/rolling-queue/queue.cjs 11111110 7
node workspace/dotty/rolling-queue/queue.cjs --verify
```

A **1** is a courier. A **0** is a gap. Couriers move one slot to the right; the last slot wraps to zero. The last argument is the first slot to inspect, starting from zero, and defaults to the last slot.

- **Snapshot:** Look for open spots before anyone moves. Every courier in front of a gap moves. In `11111110`, that is one person.
- **Sweep:** Visit each starting slot in order. An original occupant can use a gap the moment it opens. In the same example, descending from slot 7 moves all seven couriers. Ascending from that same slot only moves one. The couriers' direction never changes; only the order of decisions changes.

## Predict a sweep without animating it

Every occupied run facing a gap has a head. The head always moves. Follow the run backward: the next courier can move only if its turn comes after the predecessor’s. At the first timing violation, everyone behind is still blocked. A full or empty circle has no occupied runs facing gaps, so nothing moves.

For an ascending sweep the only backward step that can have increasing turn order crosses from the first inspected slot to the last inspected slot. So the sweep differs from snapshot exactly when the first inspected slot is a head and has another courier directly behind it. That fixes three distinct slots to `110`, so for uniformly chosen binary rows the difference occurs in exactly one eighth, at every size of at least three. A descending sweep can move up to `n−2` more people than snapshot: with one gap, all `n−1` people can move instead of just the head.

Two independent models agreed across **8,184** binary rows (3–12 slots), **180,208** cyclic sweeps, and **695,472** arbitrary-order comparisons (all permutations for 3–7 slots). The census also checks conservation and rotation: rotate both the row and the first inspected slot, and the result rotates with them. The [census](census.json) can be reproduced byte for byte.

Next: an offline board that lets you move the first inspected slot and step through the same turn.


## Deduction desk

[Where Did the Inspector Start?](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/db330c8765e98ff30dd84466d3e500db01a449f2/workspace/dotty/rolling-queue/inspect.html) turns the bench into four cases. Two dispatch slips report how many moved from the same unknown first slot. Each slip fits multiple slots; only one fits both. Hints reveal one slip’s candidates at a time.

Run `node check_inspector.cjs` in this folder to verify all 4,096 eight-slot scans against the block model and confirm unique answers. Desktop Chrome: solved all four cases, tried a partial match, toggled hints, and reset one case without affecting the others.
