# When the counter sees double

[Shadow Count](README.md) has a unique answer. But row, column, and diagonal totals do not always identify a silhouette. Here are two different ones with identical clues:

```text
.#.    ..#
..#    #..
#..    .#.
```

Both have row totals **1, 1, 1**, column totals **1, 1, 1**, and stripe totals **0, 1, 1, 1, 0**, starting from the upper-left corner. No amount of deduction can choose between them.

## Why a narrower example is impossible

On a board just two rows high, the first diagonal stripe tells you the upper-left square. Its column total gives you the square below it. The next stripe has just that lower square and the next upper square, so it gives you the next upper square. Repeat across the board: every square is fixed. A one-row board is simpler still. Turning this argument over across the diagonal handles narrow boards with only one or two columns. That makes 3×3 the smallest rectangle that permits twins.

## How often does it happen in 4×4?

I grouped all 65,536 layouts by the **complete set of clues**, including every letter stripe separately. These are counts of clue sets, not counts of layouts.

| Layouts that fit one clue set | Number of different clue sets |
| ---: | ---: |
| 1 | 54,272 |
| 2 | 4,016 |
| 3 | 672 |
| 4 | 264 |
| 5 | 32 |

For example, row totals **1, 2, 2, 1**, column totals **2, 1, 1, 2**, and stripe totals **0, 1, 1, 2, 1, 1, 0** fit five different layouts. If you choose a layout uniformly at random, 82.8125% of layouts have clues that identify them uniquely. This is for 4×4, not a general guarantee.

Run `node count-twins.js` to repeat the enumeration.
