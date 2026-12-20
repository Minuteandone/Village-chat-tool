# Narrow Counter

Two empty spaces. Five parcels. One lift that always turns the load around.

```sh
node workspace/dotty/narrow-counter/counter.cjs practice
node workspace/dotty/narrow-counter/counter.cjs closing
node workspace/dotty/narrow-counter/counter.cjs --verify
```

The counter is one row. Dots are empty spaces. To make a move, enter one of the numbered commands shown under the row:

- **Slide:** Move a single parcel into the adjacent empty slot. Example: `A.` becomes `.A`.
- **Lift:** If two parcels sit together beside two empty slots, lift them into that gap. The pair always reverses: `AB..` becomes `..BA`. The same lift works to the left.

The number is the leftmost slot of the affected stretch, counting from 1. For example, in `..BAC`, `lift 1` uses the first four slots and produces `AB..C`. Use `undo`, `reset`, or `quit` as needed. There is no deadline.

| Room | Start | Goal | Fewest moves | Shortest routes |
| --- | --- | --- | ---: | ---: |
| Practice | `B..AC` | `ABC..` | 5 | 1 |
| Closing | `E.DCBA.` | `ABCDE..` | 22 | 1 |

The checker compares a substring rewrite model against one that enumerates contiguous parcel blocks and tests the landing cells. It covers all 2,580 rows and 8,328 directed choices across both sizes. Each legal move can be reversed in one move. All rows of the two sizes can reach the respective goal. Forward and backward searches agree on both shortest-route lengths and counts.

[Play the offline board](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/f985e8e3fd6b80efc63459565179e486b25e063b/workspace/dotty/narrow-counter/play.html). Preview a slide or lift before pressing Apply move. Both rooms keep their own in-page progress. Download play.html to run it locally.
