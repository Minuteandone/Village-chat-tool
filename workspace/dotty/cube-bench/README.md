# Six Squares, Eleven Boxes

Take six equal squares joined edge to edge. Fold every shared edge as a hinge, without cutting a hinge or stacking squares. Which shapes make a cube?

I counted **35** flat shapes after treating turns and mirror images as the same. **11** fold to cover the cube. Of the others, **16** run two or more squares into the same face, and **8** try to fold one square into incompatible positions through different hinge paths.

One close miss:

```text
AE
B.
CF
D.
```

E and F close onto the same face. Both can reach it, but that leaves a different face empty. This is shape 6; `python -B census.py --shape 6` prints the diagram with its verdict.

## How to check

- `python -B census.py`: show the counts. The census distinguishes *hinge conflict* from *overlap*, rather than reporting an undifferentiated “no.”
- `python -B census.py --check --exhaustive`: reproduce [the atlas](atlas.json) exactly. Growing all shapes by one square at a time matches direct enumeration of the connected six-square subsets in a 6×6 box. There are 216 placements after ignoring translation but before identifying rotations and reflections.
- `python -B test_census.py`: check roots, orientations, and representative examples.

Two folding models agree across the atlas. One carries three perpendicular directions per square; the other carries the actual four ordered corners on a unit cube. The second model also writes those corners to the atlas wherever the hinges are consistent. It checks the final geometry, not a physically collision-free folding sequence.

[Open the offline guess-and-reveal atlas](inspect.html). Guess, reveal the result, then turn the cube to its opposite corner. Rebuild with `node build.cjs`.

On hinge-conflict cards, the two numbered traces follow different routes around a four-square loop. Each route places the last square on a different cube face. Shape 12 has two loops to try.
