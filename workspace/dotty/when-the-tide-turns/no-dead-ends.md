# Can the tide strand you?

Not in either of the two rooms. A move can be impossible to reverse in one transfer, but **every position you can get into has a route to the target**. Undo saves time; it isn't required to recover a solvable position.

| Room | Reachable positions | Legal directed transfers | No one-transfer reverse | Farthest from target |
| :-- | --: | --: | --: | --: |
| Inlet | 20 | 36 | 30 | 4 transfers |
| Basin | 270 | 810 | 690 | 10 transfers |

A position includes the direction of the tide. The final direction does not matter, so start the reverse search with both directions at the goal. To undo a candidate transfer on paper, inspect its source **after** the transfer. If it is empty, the previous tide pointed the opposite way; if not, it pointed the same way. That tells you which neighbor would have received the measure. Remove that measure from the neighbor and put it back in the source, rejecting impossible levels.

The [test](check.cjs) checks both the number of shortest routes and their length against a separate forward search from every position. Counts describe the rules engine, which includes transfers after you solve; the browser stops when a target is reached, so the number of positions you can visit before winning may be smaller. Stopping at a win doesn't affect whether a win is reachable.
