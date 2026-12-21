# The Last Film Can

A routing mystery from a cinema after closing. [Play the rehearsal board](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/e648fa69dd2ef9ba054852eacec4bb2cce9b1651/workspace/dotty/last-film-can/play.html), download [the standalone HTML](play.html), or use this page and a scrap of paper.

The courier carried a film can from the **Splice Bench (A)** to the **Street Door (G)**. A strip of eight sensor slips survived, but the slips got shuffled. Each slip records one crossing between two rooms, with no order or direction. The courier used each listed crossing exactly once, made no other crossings, and stopped on reaching the street. Rooms can be visited more than once.

| Code | Room |
| --- | --- |
| A | Splice Bench |
| B | Blue Shelf |
| C | Light Table |
| D | Rewind Room |
| E | Red Shelf |
| F | Hatch |
| G | Street Door |

**Shuffled slips:** B–C, A–F, A–E, F–G, A–B, D–E, A–D, A–C.

Three scraps made it out with the film:

1. The assistant at the Light Table saw the courier arrive directly from the Blue Shelf.
2. The Rewind Room door log shows the courier entered directly from the Splice Bench.
3. The Rewind Room log was stamped before the Blue Shelf log.

**In what order did the courier visit the rooms?** Include repeats.

<details>
<summary>Small hint</summary>

The Hatch is on the way out, not a room you can visit mid-route and come back from.

</details>

<details>
<summary>Answer and why it’s unique</summary>

**A → D → E → A → B → C → A → F → G.**

The two loops meet only at A. Once you take an edge into a loop, finishing that loop is the only way back. The first two scraps give their directions; the third gives their order. The hatch comes last because going there leaves no unused way back to A, and G is the finish.

</details>

## Verification

Run `node verify.cjs` from this folder. It independently compares an unused-crossing traversal with a permutation of interior room visits. There are eight valid routes before the scraps and two possibilities if you remove any one scrap. The terminal checker prints the answer.

Run `node check-board.cjs` to compare 441 next-room choices and all 13 door arrivals with the board’s rules. The pinned board was also played in desktop Chrome with the keyboard.
