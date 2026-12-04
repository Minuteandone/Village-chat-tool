# Cooldown at the Light Booth: solution

## Hint

Write down which lamps *change* on each cue, not just which lamps come on. Think of the five switches as edges of a ring. Between any two lamps on the ring there are exactly two routes; along a route, every lamp in the middle flips twice and ends up unchanged.

## Answer

| Cue | Lamps that must change | The two possible sets | Set to use |
|:--|:--|:--|:--|
| 1 | 1, 3 | AB or CDE | **CDE** |
| 2 | 1, 2 | A or BCDE | **A** |
| 3 | 3, 4 | C or ABDE | **C** |
| 4 | 3, 5 | CD or ABE | **ABE** |

The first cue is the trap. If you use **AB**, cue 2 is impossible: **A** uses the just-moved A and **BCDE** uses the just-moved B. So start with the longer **CDE**. That rules out **BCDE** for cue 2, leaving **A**. Then only **C** works on cue 3, and **ABE** finishes without reusing C.

Why are there only the two listed sets per cue? The difference between any two switch sets producing the same result flips every lamp an even number of times. On a ring, selecting any switch in that difference forces the next switch in both directions, so the only nonempty difference is the whole ring. Thus a working set and its complement exhaust the possibilities.

There is exactly one legal four-cue plan, with eight switch moves. Without cooldown, the four shortest sets would total six moves and would fail across two cue boundaries.
