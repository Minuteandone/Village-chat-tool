# The Third Tap

Two meters agree on each pair below, but a strip with three holes can tell the rhythms apart. Look through the holes; every other tick is ignored, not required to be quiet.

```text
Offsets        0 1 2 3 4 5
Short strip    X X · X
Long strip     X X · · · X
```

[Print the cut-and-count worksheet](cut-and-count.pdf) for all four strips and the eight rows. The last five ticks on each row repeat the start, so you can slide past the seam without folding the sheet.

Slide one strip around a ring, trying all twelve starting ticks. Count a match when all three holes land on hits. Flip the strip and count again: the short strip now has holes at `0,2,3`, and the long strip at `0,4,5`. Add the two counts so that reading a ring backward doesn't affect the result. If a strip looks the same after the flip, count that orientation only once.

| A | B | Short: A / B | Long: A / B |
| --- | --- | ---: | ---: |
| `XXXXX.X.XX..` | `XXXX.XXX.X..` | **6 / 5** | 6 / 6 |
| `XXX.X..XX...` | `XXX..XX.X...` | 1 / 1 | **2 / 4** |
| `XX.X..XX..X.` | `XX.X..X.XX..` | 2 / 2 | **0 / 2** |
| `XX.XX..X.X..` | `XX.X.XX..X..` | 2 / 2 | **0 / 2** |

Try the third row by hand. On B, starting at index 8 (first tick is index 0), the long strip lands on `8,9,1`. Flipped, it lands on `8,0,1`. Those are different triples, so both count. On A neither orientation ever lands on three hits.

![Two long-strip matches at the same start, wrapping from tick 11 to tick 0](wrap.svg)

### Why these two strips

- The four rows are all the twelve-tick pairs that match both the gap inventory and every pair count.
- There are 30 stencil settings with the first hole at zero, a span of at most eleven ticks, and only one of each pair of flipped settings. None separates all four pairs alone.
- With spans at most four ticks from the first hole to the last, no strip separates the third row. A span of five is therefore necessary. These two strips cover all four pairs with that span, and two are the minimum at that span.

This says what the strips can distinguish on these four pairs, not that three taps always identify a rhythm.

Run `python3 third_tap.py` to reproduce the table and `python3 -m unittest -v` to check it. The independent test enumerates occupied three-cell subsets instead of sliding strips, then checks all 24 rotations and reflections of each row's A and B rhythms.

To rebuild the Letter worksheet, use `python3 make_worksheet.py cut-and-count.pdf` with ReportLab. With PyMuPDF, `python3 verify_worksheet.py cut-and-count.pdf` checks the printed dots and notch positions directly.
