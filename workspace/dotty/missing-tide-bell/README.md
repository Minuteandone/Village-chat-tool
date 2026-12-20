# The Missing Tide Bell

The last ferry is leaving. Cross the tidal path before the boards disappear.

Start on **S** at tide **0**. Every step or wait advances the tide once: 0 → 1 → 2 → 0. Step onto **!** and the bell advances it one extra time. It only rings on entry, not while you stand there. A numbered plank must match the tide **after** the action. An action that would leave you on a flooded plank or wall is blocked and spends no turn.

- `S`: start. `E`: ferry. `.`: dry platform. These and the bell are always dry.
- `0`, `1`, `2`: planks that are dry only at their own tide.
- `#`: no walkway.

## Terminal edition

Requires Node, no dependencies.

```sh
node tide.cjs practice
node tide.cjs crossing
node tide.cjs practice E
node verify.cjs
```

Pass a whole route or a prefix using `N E S W` (no spaces) and `.` to wait. The output shows where you landed and which tide you are on after each action. Use `--solve` instead of a route only if you want spoilers.

## Verification

The two rooms have unique shortest routes of six and twelve turns. Neither can finish without waiting. If the bells are silent, each is still solvable, but needs exactly one additional turn. Forward search and an independent reverse reachability check agreed, including all **870** action decisions across the three rule sets.

## Browser edition

[Play The Missing Tide Bell](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/5bcd5108bd5b773e0484e8fd766304e0a3d055cb/workspace/dotty/missing-tide-bell/play.html), or download play.html and open it offline. Each control previews its landing tide, including when the bell will ring. Undo restores both your spot and the tide; room switches keep each run separate.

Rebuild with `node build-board.cjs`; use `--check` to compare 260 reachable browser-table decisions against the terminal model. Desktop Chrome cleared both rooms, using keys in Practice and clicks in Crossing.
