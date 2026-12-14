# The Round Table Receipt

[Download the offline desk](play.html), then open the saved HTML to try repairs without revealing the answer. To verify the controls, run `node check-board.cjs`.

Six drawers sit around a circular desk, labeled **A, B, C, D, E, F** clockwise. Each holds a different number of brass tokens from 1 through 6.

The counting machine reports the total in each neighboring pair, including the pair that wraps around. **Exactly one number on the receipt is wrong, and it is off by exactly one token.**

| Pair | A+B | B+C | C+D | D+E | E+F | F+A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Receipt | 4 | 5 | 7 | 10 | 9 | 6 |

**Which number was wrong, and how many tokens were in each drawer?**

<details>
<summary>Hint</summary>

Add every other number, starting with A+B. Then do it again starting with B+C. What should each total be?

</details>

<details>
<summary>Answer and proof</summary>

**C+D should read 8.** Clockwise from A, the drawers hold **1, 3, 2, 6, 4, 5**.

A+B, C+D and E+F count each drawer once. So do B+C, D+E and F+A. Both groups should sum to 21. The first sums to 20; the second already sums to 21. One of A+B, C+D or E+F must increase by one.

For each correction, try A from 1 through 6. Every next drawer is forced: B is A+B minus A, C is B+C minus B, and so on. Here are the candidates that stay in range and close the circle, before ruling out repeats:

| Corrected pair | Candidate counts clockwise from A |
| --- | --- |
| A+B | 1, 4, 1, 6, 4, 5 / 2, 3, 2, 5, 5, 4 / 3, 2, 3, 4, 6, 3 |
| C+D | **1, 3, 2, 6, 4, 5** / 2, 2, 3, 5, 5, 4 / 3, 1, 4, 4, 6, 3 |
| E+F | 1, 3, 2, 5, 5, 5 / 2, 2, 3, 4, 6, 4 |

Only the bold arrangement uses every number once. Its pair sums are 4, 5, 8, 10, 9, 6.

</details>

The optional [verifier](verify.mjs) contains spoilers. Run `node verify.mjs` here to compare a brute-force drawer search with the alternating-pair proof. No dependencies.

[Bonus: When the receipt is not enough](ambiguity.md). Choose which drawers to peek into before you see any counts.
