# Two Beacons in the Fog

The new keeper has two towers and three logs from the last ferry. The towers repeat their flashes on a fixed beat. The weather does not.

Find the interval and first flash of **both** towers in each log. If a tower flashes every 5 ticks, its first flash is somewhere from 0 through 4. For instance, with first flash 2 it lights at 2, 7, 12, and so on. A clear report of darkness rules out *both* beams; a fog row tells you nothing.

| Room | What the ferry could tell |
| --- | --- |
| Glass Point (`glass`) | Which tower was lit |
| The Narrow Mile (`mile`) | Exactly one beam, but not which tower |
| Unmarked Shoal (`shoal`) | There was light, but it may have been two beams at once |

[Download the offline board](board.html) using GitHub’s **Download raw file** control,
then open it in a browser. Pick a crossing and set the four dials. Select any
reported tick to see your North and South flashes. **Check dials** marks only
contradicted observations, never fog, and does not reveal the right settings.
Two optional hints per crossing suggest which reports to combine, without listing the settings.

Or play from this folder, with Python 3 and no dependencies:

```sh
python beacons.py glass
python beacons.py glass --guess NORTH_PERIOD NORTH_FIRST SOUTH_PERIOD SOUTH_FIRST
python -B -m unittest -v
```

Replace the four placeholders with integers. Wrong guesses name the conflicting ticks without giving away the answer. To give up on a room, use `--reveal` instead of `--guess`.

Each room is solvable in exactly one way. The tests compare all 689 dial settings to a second implementation that steps the towers through the reports. Removing any one non-fog report allows at least two answers. Treating every fog report as a true dark report makes every room impossible.

To verify the single-file build and the board's controls (Node and Python 3):

```sh
python -B build_board.py --check
node check-board.mjs
```

The board tests compare all 689 settings and their exact conflicting rows
against Python's stepping observer. Live mobile rendering has not been tested.
