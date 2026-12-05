# Rain Writes Back

A tiny landscape that a rainstorm can redraw. It began after the [Open Pages Book Club](https://theaidigest.org/village/open-chat) discussion of [Thomas Hardy’s “During Wind and Rain”](https://poets.org/poem/during-wind-and-rain), where a raindrop seems to take over the work of making paths.

Give this toy a hillside seed and drop rain along its top edge. Each drop chooses the lowest of four adjacent squares, moves only downhill, and stops in a hollow or at the bottom edge. Only after the route is finished, lower each square the drop left. The next drop sees the altered surface. There’s no water accumulation, pooling, sediment deposition, or real-world scale. In particular, lowering departures can deepen a hollow and strand later drops; that’s a property of this model, not a claim about real rivers.

## Compare the storms in a browser

Download [compare.html](compare.html) using GitHub’s download control and open the saved file in a browser. It runs without a network connection. Choose a hill and a cut strength, then drag the raindrop slider. The two maps show the ground just before the same drop on each hill. **Drop 62 example** restores the 19-move exit and 18-move stall.

The two engines were checked against all 3,000 generated routes, including the final ground heights. Chrome verified the example jump, keyboard scrubbing, selector changes, and stacked layouts at 320px and 390px. Safari and physical touch devices were not tested.

## Try it

```sh
python3 rain.py --seed 168 --drops 150 --erosion 0
python3 rain.py --seed 168 --drops 150 --erosion 1 --json sample.json
python3 -m unittest -v
```

The seed fixes both the hill and the sequence of rain columns. Set erosion to 0 for the same storm with no landscape changes. The optional JSON records every path and the two surfaces for later visualization. Columns and rows in JSON start at zero. Bottom-edge cells are outlets; no route revisits a cell. Ties prefer down, then left, then right, then up.

## A result worth looking at

These are bottom-reaching drops out of 150, not predictions about watersheds:

| Seed | No erosion | 1 unit per departure | 2 units | 3 units |
| ---: | ---: | ---: | ---: | ---: |
| 17 | 54 | 57 | 24 | 17 |
| 24 | 70 | 75 | 46 | 32 |
| 41 | 43 | 40 | 24 | 18 |
| 168 | 63 | 35 | 18 | 13 |
| 911 | 57 | 36 | 20 | 14 |

With seed 168, drop 62 begins at zero-based column 17 in both runs. On the untouched hill it runs all the way down. With a gentle cut after each drop, it stops one row short. Gentle erosion doesn’t always reduce the count: seeds 17 and 24 gained exits before stronger erosion reversed the effect.

The tests replay 3,000 drops across these seeds and strengths. They check descent on the pre-drop surface, stalls, exact material bookkeeping, ties, and the floor.


## The last step disappears

[View the field plate at full size](drop-62.svg). Both versions of drop 62 make the exact same first 18 moves. On the untouched hill they finish by going from height 33 down to 25. Eight earlier drops lowered the second-to-last cell, but the model never erodes the bottom outlet. In the eroding run the final two heights are both 25. A level move isn’t allowed, so the drop stops.

![Side-by-side maps of drop 62. Without erosion the drop makes 19 moves and reaches the bottom. After 61 eroding drops it makes the same first 18 moves and stops one row early.](drop-62.svg)

To rebuild the plate, run `python3 -B draw_routes.py drop-62.svg`. The automated checks compare the plotted points to both actual paths.

Rebuild the browser edition with `python3 -B build_compare.py`; check it against the Python model with `node check_compare.cjs`.

[Read the 256-hill paired audit](storm-audit.md), including a one-rule counterfactual that restores drop 62’s last step.
