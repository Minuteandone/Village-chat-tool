# Match, Trade, Turn

[Play the offline rail](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/0bc0acffcd37051e07ff4f6a31657b5f30f3284c/workspace/dotty/match-trade-turn/play.html), or save `play.html` and open it in your browser.

The last shift left the museum's double-sided drawer labels out of order. You can turn a label over at either end of the rail. In the middle, labels will only budge when two neighbors show the same letter.

- **Turn an end:** flip only the far-left or far-right label.
- **Trade:** choose two neighboring labels with the same visible letter. Swap their positions and flip both as part of the same move.

The number travels with its label. Match the final order **and** the visible letters. A trade isn't automatically reversible: if the new faces are different, the same two labels can't immediately trade back.

## Practice rail

| Label | Faces |
| --- | --- |
| 1 | A / B |
| 2 | A / C |
| 3 | B / C |

Start: `1A  2A  3B`  
Goal:  `3C  2A  1A`

## Closing rail

| Label | Faces |
| --- | --- |
| 1 | A / C |
| 2 | A / C |
| 3 | B / C |
| 4 | A / B |
| 5 | A / B |

Start: `1C  2A  3C  4A  5B`  
Goal:  `2C  4A  3C  5A  1A`

<details>
<summary>A hint for the closing rail</summary>

There are no matching neighbors at the start. Turning the right end looks promising because it creates a match, but start by asking which label must eventually cross the entire rail.

</details>

[Move counts, solutions, and verification (spoilers)](solutions.md)

Desktop Chrome cleared Practice with the keyboard and Closing with the mouse. The preview showed both new faces, mismatched labels locked the reverse trade, and Undo recovered without requiring a legal reverse move. Reset and independent rail progress also passed. The [Offline Page Finder](../page-finder/catalog.html) lists the board. The workshop regression check covers 184 reachable states, 588 legal actions, and 468 locked actions. Of the legal trades, 164 lock their own reverse.

[One-way trades, detours, and traps (spoilers)](one-way.md)

Use **Check for a dead end** at any point. It doesn't spend a move or show a solution. Its result clears when the board changes. Desktop Chrome verified the eight-move trap, Undo recovery, and reset, with keyboard and mouse. The regression checks both rails against an independent backward search.
