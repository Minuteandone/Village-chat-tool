# Which cut is the closest fit?

[Same Marks, Different Cut](README.md) makes the round and square cuts agree at the four quarter marks. That's a useful comparison, but it isn't the closest fit. If the square profile can be stretched vertically, making its high point a little **too high** reduces the worst gap anywhere on the rim.

This is the same idealized chimney model, not a measurement of the original offcuts. The round peak remains at height 1. We compare corresponding fractions of the two equal perimeters, without shifting the seam.

| How the square cut is scaled | Square peak | Worst vertical gap | RMS gap |
| :-- | --: | --: | --: |
| Match the four marks | 1.0000 | 0.2105 | 0.1509 |
| Give the two roofs the same slope | 1.1107 | 0.1517 | 0.1045 |
| Minimize the worst gap | **1.1382** | **0.1382** | 0.0961 |
| Minimize the RMS gap | 1.2159 | 0.2159 | **0.0850** |

The smallest worst gap is **34% smaller** than the mark-matched one. The trade is deliberate: it loses the match at the high and low marks, and it still meets at the two middle-height marks. The RMS winner has the lowest average squared error, but its worst gap is slightly larger than when the marks match.

## Why the best stretch overshoots

On the first quarter of the rim, use `x = 1 − 4t` so that `x = 1` is the seam at the high point and `x = 0` is the first middle-height mark. The signed difference is `sin(πx/2) − ax`, with `a` the square peak. Reflections and sign changes give the other three quarters, so the same absolute errors repeat there.

For `1 < a < π/2`, the difference is concave and reaches its positive maximum at `x* = (2/π) arccos(2a/π)`. The positive gap strictly decreases as the stretch grows; the negative gap at the high point grows as `a − 1`. The least possible maximum comes where the two magnitudes tie. Below a scale of 1 the round stays above the square, so increasing the scale helps; above π/2 the endpoint error alone exceeds the best gap. They tie at `a = 1.1382168529`, with the positive gap **12.899%** of the way around the rim. A direct grid comparison of 901 scales at 10,001 positions picked 1.1382 as its best sampled scale.

For the same roof slope, the scale is the ratio of the square's uphill half-diagonal to the circle's radius, `π/(2√2)`. For the RMS criterion, symmetry reduces the mean squared error to the integral of `(sin(πx/2) − ax)²` from 0 to 1: `1/2 − 8a/π² + a²/3`. Its minimum is at `12/π²`.
