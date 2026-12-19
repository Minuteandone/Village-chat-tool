# No ruined sheets

Neither room in The Traveling Stamp has a dead end. A detour can cost presses, sometimes quite a few, but the target is still reachable without Undo.

| Room | Reachable states after at least one press | Different ink pictures | Stranded | Worst shortest recovery |
| --- | ---: | ---: | ---: | ---: |
| Lobby | 1,536 | 256 | 0 | 13 presses |
| Night | 393,216 | 32,768 | 0 | 24 presses |

A state includes both the ink and the position/orientation of the last stamp. The blank starting sheet before its first press is not included; a blank sheet reached again with a stamp in place is.

## Why a move can be undone without Undo

Suppose the last stamp is **A** and you press **B**. You cannot erase the effect of B by immediately pressing B again: the stamp must turn. But **A, B, A** is legal from B. Both stamps have now been pressed twice since you were at A. Both changes cancel, and the stamp is back at A. That works for every legal move after the first press. It does not promise that the return route meets the room’s minimum.

The census also found that all first placements in each room feed into the same connected set of states. A more specific consequence: in Night, exactly one of the twelve first placements can be part of a ten-press solution; ten first placements need at least fourteen presses, and one needs eighteen. No positions or solutions are revealed here.

## What the census covers

Every press toggles two squares, so the ink count is even. On a checkerboard, every stamp toggles exactly one black square. Even black-square ink parity means the last stamp was vertical; odd means horizontal, since presses start horizontal and alternate. This leaves at most half of the possible ink patterns, and for each surviving pattern half of the placements. In these two rooms, the full search reaches that upper bound.

Run `python3 audit.py` to rebuild [audit.json](audit.json). Forward search enumerates the states. A separate reverse search starts from the target with each possible last stamp, then calculates shortest remaining press counts. Scanning all reachable states checks the distance against every forward choice. No browser files changed for this audit.
