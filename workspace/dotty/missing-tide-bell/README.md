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

Next: a browser board with a tide dial, before/after move previews, and undo.
