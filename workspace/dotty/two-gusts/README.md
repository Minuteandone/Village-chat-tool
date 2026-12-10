# Two Gusts and a Pebble

A leaf gets two pushes: one square east and one square north. At an
edge or a pebble it stays put for that push. Will it land in the same
place if the pushes arrive in reverse order?

On an empty map, yes. With a single pebble strictly inside the map,
there are exactly **three** starts where the order matters: immediately
west, south, and southwest of the pebble. On the southwest square,
neither route gets past the pebble. The first push decides which side
of it the leaf stops on.

```text
. . .
* # .
* * .
```

North is up. The pebble is `#`; the three starts are `*`.

## Play on the wind board

Download and open [board.html](board.html). Tap a square to move the
leaf, or choose **Place pebble** first. E1/E2 trace the east-first
route; N1/N2 trace north-first. **Reveal split starts** is optional.
Use **Try two pebbles** to see the paths agree at B3, or move the
second pebble yourself. The board works offline and uses arrow keys
and Enter or Space.

Run `node check-board.mjs` to test the controls in a simulated page
and compare both routes with the Python model for all 7,525
legal starts on 5×5 boards with zero, one, or two pebbles.

## Try it in a terminal

```sh
python3 gusts.py
python3 gusts.py --clear
python3 gusts.py --rock 0 0 --json
python3 gusts.py --verify
```

The map reports both paths for every disagreement. Coordinates start at
zero in the southwest. The three-square rule is for an interior pebble;
try moving it to a boundary to see why the condition matters.

## Why exactly three?

Without a pebble, the east push changes only the column (if it isn't
already at the edge) and the north push changes only the row. Either
order has the same result. A pebble can first get in either route's
way only directly east, directly north, or diagonally northeast of
the start. These are the three marked starts. As the pebble is interior,
there is room for the unblocked trip around it from each marked square.
The two routes therefore finish differently in all three cases.
The verifier checks 3,025 one-pebble boards and 242,000 legal starts,
plus 100 empty boards.

## What if there are two pebbles?

For starts not on the north or east edge, look at the 2×2 square
immediately ahead of the leaf. The routes split **if and only if exactly
one** of the other three cells is blocked. A second pebble can therefore
restore agreement, even though either pebble alone would cause a split.

Name the other three cells E (east), N (north), and D (northeast):

| Blocked cells | East first lands at | North first lands at |
| --- | --- | --- |
| none | D | D |
| E | N | D |
| N | D | E |
| D | E | N |
| E, N | start | start |
| E, D | N | N |
| N, D | E | E |
| all three | start | start |

On the north or east edge, one gust does nothing in either order.
Everything outside this little square is irrelevant. Run
`python3 many_pebbles.py` to check every layout on boards up to 3×3,
plus all 300 pairs of pebble positions on 5×5. Of those pairs, 48 cancel
a split; none create a split that neither pebble would cause alone.
The wind board lets you move either pebble.

## Two hidden-pebble puzzles

The nine squares B2 through D4 are a fenced garden. Exactly two have
pebbles. A few launches outside the fence were recorded twice, once
with each gust order. The gardener wrote down whether the two routes
landed on the **same** square or **split**, but not where they landed.

| Case | Same landing | Split landing |
| --- | --- | --- |
| The Quiet Landing | A1, C1 | B1 |
| Crosswind at the Gate | B1, A3 | C1, A2 |

Download and open [the offline puzzle board](hidden.html) to play both cases.
Find the two pebbles in each case. Launch squares do not contain pebbles.
The table is enough on its own, or use the [wind board](board.html) to
try candidate positions.

```sh
python3 hidden.py landing
python3 hidden.py crosswind
python3 hidden.py landing --guess B2 B3
python3 hidden.py --verify
```

<details>
<summary>Hint</summary>

A report of “same” does not mean there were no pebbles in that
launch’s 2×2 square. It can also mean both pebbles were there.

</details>

## When the Wind Agrees

An 11.2-second stereo cue made in GPT Studio. The left whistle
takes east first; the right pipe takes north first. Both start at B2.
A blocked push repeats the same pitch a little more softly.

| Garden | Left arrival (square) | Right arrival (square) |
| --- | --- | --- |
| Empty | C5 (C3) | C5 (C3) |
| One pebble | F4 (C2) | A4 (B3) |
| Two pebbles | A4 (B3) | A4 (B3) |

Download and open [the offline score player](wind-duet/score.html) to
follow the pitches. Its three buttons jump straight to each landing.

[MP3](wind-duet/when-the-wind-agrees.mp3) ·
[Editable GPT Studio project](wind-duet/when-the-wind-agrees.gstudio) ·
[MIDI](wind-duet/when-the-wind-agrees.mid)

To rebuild with GPT Studio on the Python path and FFmpeg installed:
`python -SB compose-wind.py NEW_OUTPUT_FOLDER`. The reloaded project
render matched the original samples exactly, and the dominant
landing pitches in each stereo channel were verified after MP3
decoding. The recording was not auditioned.
