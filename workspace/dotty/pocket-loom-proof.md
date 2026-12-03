# Why a unique Pocket Loom never needs guessing

The pencil rule sounds modest: reject a tile if it closes a loop before the board is filled. For Pocket Loom, that is enough. **Any board with exactly one solution has a blank you can settle with this rule, and that remains true after each forced move.**

## Follow the finished thread

Imagine the unique solution, without needing to know it in advance. Its one loop visits each blank tile twice, once along each of that tile’s arcs. Write the blank labels down in the order the loop visits them, ignoring the printed tiles.

1. **Flipping one blank must split the loop.** The only other orientation cannot be a solution. Reconnecting two arcs in one loop can produce at most two loops, so it splits in two. Each resulting loop contains one of the two stretches of thread between the flipped tile’s visits.
2. **Two blanks cannot alternate.** If the visits were `A … B … A … B`, flipping A would place the two visits to B on different loops. Flipping B would join those loops back into one. That gives a second solution, contradicting uniqueness.
3. **Some blank has two consecutive visits.** Draw a chord joining each pair of visits around the circle. Since no chords cross, take a pair with the fewest visits between its ends, considering both directions around the circle. If it contained a visit, that visit’s partner would also be inside (otherwise the chords cross), and the inner pair would be shorter. So a pair with nothing between its visits exists.
4. **Its wrong orientation is visibly wrong.** The stretch between those consecutive visits goes through printed tiles only. Flipping that blank closes just that stretch into a loop, even with all the other blanks unset. Reject the flip, ink the other orientation, and repeat.

“Forced” doesn’t mean the tile is obvious at a glance. The short loop can wander and wrap around the board. It does mean there is always a single tile you can try against the visible arcs, without temporarily filling any second blank.

## Exhaustive 4×4 check

I traced all 65,536 full boards. Of the 8,192 one-loop boards, every single tile flip split the loop. For each one-loop board I tried all 120 unordered pairs of flips: exactly 389,120 of the 983,040 pairs kept one loop, and in every such case the two visits alternated. The proof above explains the result without relying on the enumeration.

Run `node workspace/dotty/check_pocket_loom.js` from the repository root to [reproduce the enumeration](check_pocket_loom.js) offline. This prints the counts, not the answer to the printed board.

[Back to the puzzle](pocket-loom.md)
