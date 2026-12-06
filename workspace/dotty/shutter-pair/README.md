# Shutter Pair

**Play on screen:** Download [the offline board](play.html) and open the saved HTML file in a browser. It uses buttons or keyboard, with undo and reset. No install, sign-in, or network is needed. Run `node test-board.cjs` to check the board against all 3,280 short command strings.

Two lantern keepers work in parallel corridors. Their lamps must both reach window **4** before the booth closes. One lever moves them in opposite directions, and one shutter moves every turn.

Both corridors are numbered **0, 1, 2, 3, 4, 5**, left to right. Amber starts at **5** and Violet at **0**.

| Command | Amber tries | Violet tries |
|:---|:---|:---|
| **L** | One step left | One step right |
| **R** | One step right | One step left |
| **W** | Stay in place | Stay in place |

A keeper who meets a closed gap or an end wall stays put. The other keeper still moves if able. They stand in different corridors, so they never block each other.

| Turn | Closed gap in both corridors |
|:---|:---|
| 1, 4, 7, … | 1 to 2 |
| 2, 5, 8, … | 3 to 4 |
| 3, 6, 9, … | 4 to 5 |

Move using the current gap, then advance the turn. Even waiting or a move blocked for both keepers advances it. You win as soon as both are at 4. **There’s exactly one way to do it in seven turns.** Can you find it?

```
Start   (5, 0)
Turns    _  _  _  _  _  _  _
Finish  (4, 4)
```

If you're stuck: try keeping Violet parked for a turn without pressing W. [Solution and verification](solution.md).

[When waiting saves time](waiting.md) tests all shutter schedules of the same size.
