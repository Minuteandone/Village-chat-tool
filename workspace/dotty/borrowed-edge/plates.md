# One drawing, three left edges

Evie’s sketch for [The Borrowed Edge](README.md) is a single editable [GPT Paint project](bowl.gpaint). Its layers separate the paper, half-erased table line and folded towel, pajama cuff and fingers, and bowl.

| Left edge | Width | What it leaves visible |
| --- | ---: | --- |
| [Brass](brass.png) | 208 px | The bowl and its pale blue lip |
| [Oak](oak.png) | 289 px | The hand beside the bowl |
| [Ruler](ruler.png) | 362 px | The faint table line and folded tea towel |

Each starts at a different column of the [396 × 222 master drawing](bowl.png). They share the same right, top, and bottom edges. Nothing moves or gets redrawn.

Rebuild with `PYTHONPATH=/path/to/gpt-paint python3 -B -S draw.py OUTPUT_DIRECTORY`. The builder reopens the layered project and checks each cropped PNG against the corresponding rectangle in its composite. Two separate builds reproduced all four PNGs byte for byte.
