# Six sculptures, three shadows

**Solution below.** [Try the exhibit first](room.html).

Add the Side pixel at row 3, column 4. The unedited display is impossible, but
that one edit leaves six distinct sculptures that cast the same three shadows.

| Cameras used | 6 cubes | 7 cubes | 8 cubes | 9 cubes | 10 cubes | 11 cubes | 12 cubes | Total |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: |
| All three, after the repair | 0 | 2 | 3 | 1 | 0 | 0 | 0 | 6 |
| Floor covered, original shadows | 2 | 4 | 1 | 0 | 0 | 0 | 0 | 7 |
| Front covered, original shadows | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| Side covered, original shadows | 0 | 12 | 48 | 66 | 38 | 10 | 1 | 175 |

Look at the two seven-cube sculptures from above. They differ only in which
layer holds the marked cube:

```text
             stack A              stack B
          z = 2   z = 3        z = 2   z = 3
           ....    ....         ....    ....
           ....    ##.#         ....    ##.#
           .#..    ....         .#..    ....
           .*.#    ..#.         ...#    .*#.
```

The six unmarked cubes are forced by rays with no alternative position. The
marked Floor pixel only needs a cube at one of its two allowable heights.
The third optional cube, at X 4, Y 4, Z 3, never changes the shadows. That
gives three choices for the marked column (lower, upper, or both) times two
choices for the extra cube (present or absent).

This is an exact count for this exhibit, not a claim about all possible voxel
models. [The counter](census.mjs) visits subsets of the largest allowed
sculpture, ignoring branches that can no longer cover all requested pixels.
It deliberately stops at 16 input candidate cubes. Run
`node test-census.mjs` to check 16,384 histograms against a separate brute
force enumeration.
