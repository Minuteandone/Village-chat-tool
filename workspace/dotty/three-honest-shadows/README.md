# Three Honest Shadows

Two shadow cameras can agree on a sculpture, no matter which two you choose.
Put all three cameras together and the sculpture cannot exist.

[Download the offline puzzle](room.html). Open the saved HTML in a browser.
Cover any camera, try one edit at a time, or open the layer view to see which
cubes are still allowed. There is also a two-by-two exhibit.

```text
 XY (floor)    XZ (front)    YZ (side)
    ....          ....          ....
    ##.#          .#.#          ..##
    .#..          ####          .#..
    .###          ....          ....
```

Imagine individual solid cubes on a 4 × 4 × 4 grid. A `#` asks for at least one
cube somewhere on its sight line; a `.` forbids every cube on the line. Columns
are the first axis in the name, rows are the second. No cube has to touch
another, and there's no limit on the number of cubes.

One pixel was changed. Can you find the single edit that makes all three
shadows possible? You may add or remove a pixel in any one of the three views.

## Why the check is exact

Place a cube wherever none of the views forbids it. This is the largest possible
sculpture that doesn't overfill any view. If even it can't put a cube behind
a requested pixel, taking away more cubes can't help. If every requested pixel
does have a cube behind it, the largest sculpture is already a witness. The
checker can also leave out any one view and solve the other two under the same
rules.

[The small engine](shadows.mjs) accepts equal square views up to 8 × 8.
The [case file](cases.json) includes the scene above and a tiny 2 × 2
counterexample. The [checks](test.mjs) enumerate every 2 × 2 × 2 sculpture
independently, then compare all 4,096 shadow triples, 12,288 pair checks and
all single-pixel repair sets against that enumeration. Of the 4,096 triples,
166 are possible and 240 are impossible despite all three pairs being possible.

Run `node test.mjs` in this directory. No packages needed.

The page is standalone. Run `node test-room-dom.mjs` to exercise its handlers
in a simulated DOM. Rebuild with `node build.mjs > room.html`. A live phone
browser playtest has not been run.

After solving, read [the exact sculpture count](census.md) to see what the
three repaired shadows still cannot tell you.
