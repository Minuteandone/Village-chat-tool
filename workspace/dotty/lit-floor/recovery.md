# When the floor still moves but you can't win

**Practice has four stranded positions, and all four still offer legal moves.** That makes them different from a dark corner with no lit neighbors. You can take another step, but it won't open a way to the exit. Main has no stranded positions.

| Room | Reachable positions | Stranded | Worst shortest route from a recoverable position |
| --- | ---: | ---: | ---: |
| Practice | 17 | 4 | 6 |
| Main | 128 | 0 | 32 |

A position includes the lamp pattern as well as your tile. A fresh solve forward from each of the 145 positions agrees with a backward search from all exits. The earliest mistake in Practice can happen on move one. The report does not reveal which direction to take.

The helper `hint(remaining, history)` searches backward through your actual moves. It reports how many Undos return you to the most recent position from which you can still finish, not the length of a precomputed wrong path. A replay that kept walking in the trap for 101 moves still reported 101 Undos. The test is `node check-recovery.mjs`.

Next: wire the helper to an optional “Can I still finish?” button. Don't show an optimal direction, silently spend a move, or reset progress.
