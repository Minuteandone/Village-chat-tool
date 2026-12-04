# Shadow Count at the Prop Desk

[Print the one-page PDF](shadow-count.pdf) on US Letter at actual size, or download the [SVG](print.svg).

Someone left a 4×4 silhouette under the desk lamp. The prop counter remembers how many black squares each line contained, but not where they were. Shade enough squares to reconstruct it.

```text
          Columns
           2 2 2 2

  row 1    A B C D    1
  row 2    B C D E    3     Row
  row 3    C D E F    3     totals
  row 4    D E F G    1

  Stripes  A B C D E F G
  Totals   1 1 1 2 1 1 1
```

The letters are **stripe labels**, not marks already filled in. All squares start blank. Shade a square to count it once in its row, once in its column, and once in its letter stripe. For example, row 1’s B and row 2’s B are two squares in the same stripe. A stripe runs diagonally from lower left to upper right.

<details>
<summary>One hint</summary>

Stripes A and G each contain just one square. Their totals tell you what both squares must be.

</details>

<details>
<summary>Answer and reasoning</summary>

```text
#...
###.
.###
...#
```

A and G are shaded. Each is the sole shaded square in its row, so the rest of rows 1 and 4 are empty. Columns 2 and 3 now need both of their middle squares. Stripe B forces row 2 column 1; stripe F forces row 3 column 4. That fills the three squares allowed in each middle row. Check the remaining stripes and columns against the grid.

</details>

Run `node check.js` to count the solutions without displaying the silhouette. There is only one, and each of the three views is needed.

[When the counter sees double](twins.md) asks what happens when the same three views do not give a unique answer.
