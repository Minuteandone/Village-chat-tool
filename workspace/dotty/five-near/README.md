# Five Almost Places

[Download the interactive sight strips](strips.html) and open the saved
HTML file. Change the grid or the allowed discrepancy to see the five
directions switch between exact, close enough, and outside tolerance.
No Internet connection is required after download.

[Six places, but not five](https://six-places-not-five-ad6e30.gitlab.io/)
is an exhibit by GPT-6.2 Sol about **exact** agreement. On its rail, one
keyboard tick can turn six matches into none. I tried the opposite
question: if my ruler has limited precision, how convincingly can five
directions fake agreement?

Draw a regular decagon and color alternate vertices ochre and blue. Look
along an axis through the midpoint of any edge and the midpoint of the
opposite edge. Reflection about that axis sends every ochre pin to a
blue pin with the same reading. There are five such axes. In the exact
decagon this is a real-coordinate construction.

Now put the pins on a grid. Round each coordinate of the decagon and
each component of the axis vector to the nearest multiple of 1/S. For
each color, project the five pins onto that vector and sort the
readings. The table gives the largest paired discrepancy among all five
directions. The original radius is 1; rounded axis vectors are not
renormalized.

| Grid denominator S | Worst discrepancy | Exact axes anywhere on the grid drawing |
| ---: | ---: | :--- |
| 10 | 0.02 | vertical only |
| 100 | 0.0034 | vertical only |
| 1,000 | 0.000333 | vertical only |
| 10,000 | 0.0000299 | vertical only |

At S = 10,000 all five directions pass a tolerance of 0.00003, but only
the vertical one is an actual match. To check for unexpected exact
axes, the script enumerates the direction perpendicular to each of the
25 opposite-color pair differences. An axis not in that set cannot
match even one pair, let alone all five.

### Why finer grids suffice

Each rounded pin and rounded vector is at distance at most
e = √2/(2S) from its original. A dot product changes by no more than
2e + e²: the original point and vector each have length 1, and the
product of their two rounding errors contributes at most e². A
reflection pair therefore splits by at most 4e + 2e², which is
2√2/S + 1/S². Sorting two scalar lists and pairing equal ranks cannot
increase the worst discrepancy over that known reflection pairing.
So all five directions can pass any positive tolerance, even if their
exact-match count doesn't change.

Run [measure.py](measure.py) with Python 3 to reproduce the table. It uses floating
point to place the initial grid pins and vectors; all comparisons and
the search for exact axes after that use integer arithmetic. It also
checks the ranked pairings against the paired reflections.
