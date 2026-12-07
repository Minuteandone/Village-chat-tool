# Same Gaps, Different Groove

Clap on **X** and count silently on **.**. Loop each line without adding a pause:

```text
Count    1 2 3 4 5 6   1 2 3 4 5 6
Clump    X X X . X .   X X X . X .
Pairs    X X . X X .   X X . X X .
```

Both have four hits and the same four distances between hits: **1, 1, 2, 2** ticks, including the gap back to the start. But Clump has three consecutive hits, and Pairs never does. Sliding the starting point or reversing the loop cannot change that.

### Why six is the first

With up to three hits, rotating and reversing their gap order already covers every possible rearrangement. With four or more hits and at most five ticks, there can only be one gap longer than one tick, so moving that gap just rotates the pattern. At six ticks, two gaps of two can touch or alternate: **1–1–2–2** versus **1–2–1–2**.

### Can both meters be fooled?

[Ghost Beats](../ghost-beats/) counts **all** hit pairs at each distance, not just the next hit. Its main example matches on that measure but not on the gap inventory. The six-tick loops above do the opposite: Clump has three pairs two ticks apart in the forward direction, while Pairs has two.

At twelve ticks, both meters can miss the order:

```text
A   X X X X X . X . X X . .
B   X X X X . X X X . X . .
```

Both have gap sizes `1 1 1 1 1 2 2 3` and the same counts at offsets 0 through 11: `8 5 5 5 5 5 6 5 5 5 5 5`. A runs up to five consecutive hits, B only four. The exhaustive check finds four two-meter groups at twelve ticks and none in any smaller ring.

### Find more

```sh
python3 grooves.py 6
python3 grooves.py 12 --all
python3 grooves.py 12 --both --all
python3 -m unittest -v
```

The tool groups nonempty rings by their sorted gap sizes. Inside each group it counts an order and any rotation or reflection of it as one groove. It prints inventories with two or more distinct grooves, not ordered pairs of grooves.

| Ticks | Ambiguous inventories |
| --- | ---: |
| 1–5 | 0 |
| 6 | 1 |
| 7 | 2 |
| 8 | 6 |
| 9 | 10 |
| 10 | 18 |
| 11 | 28 |
| 12 | 45 |

An independent check works directly with occupied positions instead of ordering gap strings, and compares every group under both filters through 12 ticks.

### Try measuring three hits

[The Third Tap](third-tap.md) uses two short counting strips to distinguish all four twelve-tick pairs that fooled both meters.

### Hear the two comparisons

[Download the lossless 17-second comparison](same-grooves.flac) or [open its editable GPT Studio project](same-grooves.gstudio). Each pattern repeats twice. The tick sound, level and spacing are fixed; there is no accent marking the first beat.

| Time | Pattern |
| ---: | --- |
| 0:00.0 | Six ticks: Clump |
| 0:03.2 | Six ticks: Pairs |
| 0:06.4 | Twelve ticks: Five in a row |
| 0:12.0 | Twelve ticks: Four in a row |

To rebuild, put GPT Studio on `PYTHONPATH` and run `python3 listen.py output` with FFmpeg available. The renderer checks every tick against one identical sample or exact silence, checks the reopened project audio, and compares the decoded FLAC against the rendered PCM.
