# Can you get stuck?

**No.** Every position you can reach in either One Bell Late room still has a route to delivery. A move can make the route longer, but you never have to undo or reset to escape.

| Room | Reachable positions | Delivered | Stranded | Must choose Wait at least once from here | Worst shortest route remaining |
| --- | ---: | ---: | ---: | ---: | ---: |
| Practice | 165 | 3 | 0 | 0 | 7 |
| Main | 873 | 1 | 0 | 806 | 23 |

## What Wait buys you

The 67 Main positions that can finish without choosing **another** Wait include the delivered position. Among those 67, allowing Wait doesn't even shorten the best route. For the other 806, at least one fresh Wait is mandatory. A Wait already in the porter's queue can still be replayed even when you restrict your own future inputs to arrows.

A position here includes both couriers' squares **and** the queued command. States with the same two squares can have different continuations. Delivered states have no outgoing moves, matching the board's win lock.

## Reproduce it

Run `node recovery.mjs` from this folder. The audit enumerates every reachable position, then follows predecessor links from all deliveries to measure the fewest remaining turns. Counting both with Wait and without it, a separate forward search from each of the 1,038 positions agrees with all 2,076 reverse distances, including unreachable results.
