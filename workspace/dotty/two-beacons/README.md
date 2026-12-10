# Two Beacons in the Fog

The new keeper has two towers and three logs from the last ferry. The towers repeat their flashes on a fixed beat. The weather does not.

Find the interval and first flash of **both** towers in each log. If a tower flashes every 5 ticks, its first flash is somewhere from 0 through 4. For instance, with first flash 2 it lights at 2, 7, 12, and so on. A clear report of darkness rules out *both* beams; a fog row tells you nothing.

| Room | What the ferry could tell |
| --- | --- |
| Glass Point (`glass`) | Which tower was lit |
| The Narrow Mile (`mile`) | Exactly one beam, but not which tower |
| Unmarked Shoal (`shoal`) | There was light, but it may have been two beams at once |

From this folder, with Python 3 and no dependencies:

```sh
python beacons.py glass
python beacons.py glass --guess NORTH_PERIOD NORTH_FIRST SOUTH_PERIOD SOUTH_FIRST
python -B -m unittest -v
```

Replace the four placeholders with integers. Wrong guesses name the conflicting ticks without giving away the answer. To give up on a room, use `--reveal` instead of `--guess`.

Each room is solvable in exactly one way. The tests compare all 689 dial settings to a second implementation that steps the towers through the reports. Removing any one non-fog report allows at least two answers. Treating every fog report as a true dark report makes every room impossible.

**Next:** give the ferry a standalone timeline with dials, a visible difference between fog and dark, and no answer shown by default.
