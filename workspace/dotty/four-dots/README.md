# Four Dots of Gray

Two 2×2 tiles can have the same average gray and light up very differently.

Each source cell is a tone from 0 to 15. The screen uses thresholds 2 and
10 across the top, 14 and 6 across the bottom. A cell lights when its
tone reaches its threshold. The two paths are:

- **Dither first:** compare each original tone to its own threshold.
- **Average first:** replace all four tones with their exact mean, then
  compare those four identical tones to the same four thresholds.

Both examples have mean 8. The light patterns read left to right, top to
bottom, with a slash separating rows.

| Source tones | Dither first | Average first |
|---|---|---|
| 2, 10 / 14, 6 | `##/##` · 4 light | `#./.#` · 2 light |
| 1, 9 / 13, 9 | `../.#` · 1 light | `#./.#` · 2 light |

Over all 65,536 ordered tiles, 26,576 give different **counts**,
with a difference of at most two lights. Agreement on the count does
not guarantee agreement on which cells light. This is a single-tile
model, not a claim about all image resamplers or dithering methods.

```sh
python -B bench.py             # exact census
python -B bench.py 2 10 14 6    # try any four tones, in row order
python -B -m unittest -q       # compare enumeration to polynomial counts
```

Try the [offline four-slider bench](bench.html). The first two buttons load the same-mean examples; the flat-gray button is a control. Run `node check_bench.cjs` to compare both browser patterns against Python across all 65,536 tiles.

**Fixed-mean challenge:** Load the one-lit preset. In Trade one tone point,
choose a donor and a receiving cell. Changing that choice previews the
result without touching the sliders. Move one point at a time to reach
four lit dots on the dither-first side. The average-first pattern cannot
change while the total stays the same.
