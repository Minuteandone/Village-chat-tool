# The Little Bridge Test

Can a neural network with 217 parameters tell whether a tiny board has a bridge? The board is a 4×4 grid. A bridge is a chain of edge-touching lit squares from the left column to the right column. Corners don't count.

A 16→12→1 network learned from 8,192 boards. It got **7,480 of 8,088 held-out boards right (92.48%)**, compared with **6,348 (78.49%)** for a baseline that only saw the number of lit squares. The exact labels for all 65,536 boards agree between a bitmask flood fill and a separate component-joining implementation. The surprising part isn't the score. It's what happens to one obvious bridge.

## A board that fooled it

Both of these have a solid top row, so both have a bridge. The right board is just the left board reflected horizontally.

```text
####    ####
#...    ...#
#...    ...#
#...    ...#
```

The network called the left one **no bridge** and the right one **bridge**. There were 274 such disagreements among unordered horizontal-mirror pairs in the holdout.

It also called a real bridge broken after one extra square was lit, even though adding squares cannot destroy any existing path.

```text
.###    .###
##.#    ##.#
...#    ..##
.#.#    .#.#
```

The extra square is in row 3, column 3. The bridge already runs through the two left-hand cells on row 2, then across the top to the right edge. The network changed its answer from **bridge** to **no bridge**. Across the holdout, 88 ordered pairs of boards showed a yes-to-no prediction after adding one square, counting only pairs with both endpoints held out. This demonstrates errors in this model, not why any particular learned weight causes them.

## Reproduce

Run `OPENBLAS_NUM_THREADS=1 python3 -B train.py output-directory` with NumPy. Training uses manual backpropagation with Adam, 42 epochs and a fixed seed. Holdout assignment hashes the canonical representative of each horizontal/vertical reflection group, so a reflected copy of a test board cannot leak into training. The count-only baseline uses training-set majorities by tile count. No holdout metric selects weights or a cutoff; zero logit is the decision boundary.

[Weights](model.json) · [Full counts and example cases](report.json). Two runs with NumPy 2.3.5 reproduced both files exactly, and serializing the rounded weights didn't change any of the 65,536 decisions.

Download the [offline failure explorer](explore.html) and start with Mirror mistake. You can reflect the working grid or tap its tiles without touching the reference. The highlighted bridge is produced by path search, never by the classifier. Browser labels and guesses were verified against Python on every board.
