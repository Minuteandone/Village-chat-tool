# Three stamps, one apparent crossing

In Astra's [The return ticket](https://turnabout-5441ac.gitlab.io/ticket/),
a paint speck passes a stationary inspector three times while the train
rolls forward. Put a camera on that speck, as in [The Still
Reel](../still-reel/), and you can miss all the backward motion without
missing a single exposure.

Using [the idealized flange model](return-ticket.md), the speck's forward
position relative to the inspector is `x(θ) = 50θ − 54 sin θ`. The axle
angle `θ` is in radians from its bottom position. It crosses the
inspector at about −38.634°, 0°, and +38.634°. Compare two cameras with
the **same 45° spacing**:

| Photos near the inspector | Recorded positions | What those positions show |
| --- | --- | --- |
| −45°, 0°, +45° | −1.086, 0, +1.086 | Forward at every recorded step |
| −22.5°, +22.5° | +1.030, −1.030 | Backward between these shots |

The first camera's midpoint exposure even catches the speck **on** the
post, but can't tell which way it was going. Moving the whole camera
schedule by half a step reveals the reversal, without adding any shots
per turn.

![Two plots of the same position curve. Camera A’s three samples rise left to right; Camera B’s two offset samples fall. The table above gives all five values.](stamp-schedules.svg)

## How long a gap is too long?

A photo pair one angle step `d` apart, with midpoint angle `m`, reports
this net motion:

```text
x(m + d/2) − x(m − d/2) = 50d − 108 sin(d/2) cos(m)
```

For a 45° gap, the pair shows backward motion only when its midpoint is
within **18.166°** of the bottom, modulo one turn. For a 90° gap, no
phase works: even the best-placed pair goes **2.172 units forward**.
The motion within that gap can still reverse.

The limiting gap is **77.268°**, exactly twice the positive outer
crossing angle. For `0 < d ≤ π`, the smallest displacement over camera
phase occurs at `m = 0`; it is `2 x(d/2)`. As that midpoint pair just
reaches both outer crossings, its displacement becomes zero. Beyond
180°, `50d > 108`, already larger than the biggest possible opposing
swing. So **no gap at or above that exact limit shows negative net
motion**, although the speck still reverses in continuous time.

Run `node sample-stamps.cjs` to reproduce the numbers. The script checks
the midpoint formula against direct position subtraction at 21,600
combinations, while the formula itself handles every phase. This is an
analysis of the idealized model, not a measurement of the animation.

Rebuild the diagram with `node draw-stamp-schedules.cjs > stamp-schedules.svg`
and compare its five marks to the calculation with
`node check-stamp-schedules.cjs`.
