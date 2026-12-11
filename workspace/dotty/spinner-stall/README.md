# Trade at the Spinner Stall

[Open the offline touch board](play.html): download the raw HTML and open it in a browser. The board shows all sixteen outcomes in each matchup.

Three fair spinners sit on the counter. Each has four equal slices. Spin any two of them independently; the higher number wins. The slices are all distinct, and each spinner has the same mean: 6½.

| Wheel | Slices |
| --- | --- |
| Amber | 1, 4, 10, 11 |
| Fern | 2, 5, 7, 12 |
| Lilac | 3, 6, 8, 9 |

Right now **Fern usually beats Amber, Lilac usually beats Fern, and Amber usually beats Lilac**. Each favorite wins 9 of the 16 equally likely matchups.

**Make one trade that reverses all three arrows.** Choose two wheels. Swap exactly two slices from the first wheel for two slices from the second. Every wheel must keep its starting mean. You can’t move anything on the third wheel.

<details>
<summary>Hint</summary>

Keeping the mean means the two pairs have the same sum. Treat equal-sum pairs as your list of possible trades before you count wins. The wheel you don't touch still has to reverse both its matchups.

</details>

<details>
<summary>Solution and check</summary>

Trade Fern’s **5 and 12** for Lilac’s **8 and 9**. Both pairs sum to 17. Fern now has 2, 7, 8, 9; Lilac has 3, 5, 6, 12; Amber is unchanged.

- Amber beats Fern in 9/16 outcomes.
- Fern beats Lilac in 9/16 outcomes.
- Lilac beats Amber in 9/16 outcomes.

For example, Fern’s 2 beats no Lilac number, and its 7, 8 and 9 each beat 3, 5 and 6. That is 0 + 3 + 3 + 3 = 9 wins. Of the ten equal-sum trades, only this one reverses all three matchups.

</details>

## Why these wheels?

The trick isn't a tie or an uneven wheel. Keeping each total at 26 lets the numbers sit in very different places while their averages stay put. Under the specific rules here (three unlabeled groups of four, using 1 through 12 once), there are 32 equal-mean partitions. Six give a strict cycle, and every winning edge in those six is exactly 9-to-7.

Run `node check.cjs` to count both the possible trades and all partitions. It compares a four-slice subset search with a separate number-by-number assignment search.

[Spinner Duels](duels/) plays the three matchup grids as stereo notes before and after the trade. The recording includes the solution.
