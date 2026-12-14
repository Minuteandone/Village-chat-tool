# The Switch That Forgot the First Bit

[Download the offline trace explorer](explore.html), then open it locally to step through the failure or try your own bit string.

A light starts off. A `1` flips it; a `0` leaves it alone. A tiny recurrent network sees one bit at a time and has to report whether the light ends on. There is no hand-coded switch in the model: it learns four recurrent tanh units and a single output logit from examples.

**Getting every training question right didn't always mean the model learned the switch.** Four seeds solved all 30 training strings. Three of those solved every tested longer string. The fourth passed training and failed at the very next length.

| Seed | Training, lengths 1–4 | First unseen length, 5 | Length 12 |
| ---: | ---: | ---: | ---: |
| 1 | 29/30 | 29/32 | 2424/4096 |
| 2 | 30/30 | 32/32 | 4096/4096 |
| 3 | 25/30 | 21/32 | 2055/4096 |
| 4 | 30/30 | 32/32 | 4096/4096 |
| 5 | 25/30 | 21/32 | 2058/4096 |
| 6 | 29/30 | 26/32 | 2559/4096 |
| 7 | 30/30 | 32/32 | 4096/4096 |
| 8 | 30/30 | 28/32 | 2404/4096 |

For seed 8, `10100` is the first failing five-bit string in binary order. The two ones should return the light to off; the model predicts on. Seeds 2, 4 and 7 answered all **8,160** held-out strings correctly, not just the two lengths shown in the table. That is still a finite test, not a proof that the learned rule works at arbitrary lengths.

## Reproduce

Run `node train.mjs` to print the [full report](results.json). There are 29 trainable numbers. Each trial resets the hidden state to zero for every string, does 600 full-batch Adam updates on the 30 strings of lengths 1 through 4, and never fits on lengths 5 through 12. All eight seeds are reported, including those that didn't fit the training set. The seeds initialize weights only, not the task or data. No packages, checkpoint downloads, or external data.

The maximum finite-difference discrepancy in the 29 gradients checked was about `1.8e-11`. An independent count of the ones agreed with the XOR labels for every string through length 12. The report was also regenerated exactly in the execution runtime; the least significant digits of floating-point measurements may vary elsewhere.

Next question: do the successful seeds settle into two distinct regions of hidden state, while the training-perfect failure visits a third?

## Looking inside the switch

Seed 8 doesn't fail as soon as it sees the first bit. On `10100` it correctly reports **on, on, off, off**, then flips its prediction back on at the final zero. Its final score is +3.71 (positive means on). On `00100`, where on is correct, it ends at a remarkably similar +3.67. Those two strings differ only in the first bit. This is one measured failure, not a claim that the model always ignores its first input.

| Prefix | Correct light | Seed 8 score | Seed 2 score |
| --- | --- | ---: | ---: |
| `1` | On | +6.02 | +4.55 |
| `10` | On | +3.96 | +7.28 |
| `101` | Off | −5.00 | −5.88 |
| `1010` | Off | −2.63 | −7.76 |
| `10100` | Off | **+3.71** | −7.31 |

### A stronger check than counting examples

For each model, group states by the real light state and the last two input bits. That gives eight axis-aligned boxes in the network’s four hidden coordinates. Starting from all two-bit prefixes, widen each box until applying either input to the whole box fits inside the corresponding destination box. The real light state labels the boxes for this audit; it is **not** fed to the network. Check the output sign throughout each box, not merely at the states seen in testing.

For seeds **2** and **4**, all 16 transitions stayed inside their destinations. The weakest signed output margins across the boxes were **5.25** and **5.22** respectively, with startup prefixes checked separately. Once a state is inside a passing box, the same check applies after the next bit, with no fixed length cutoff. The enclosures use padded floating-point bounds rather than formally verified arithmetic, so this is an inductive numerical check, not a machine-checked theorem.

Seed **7** also passed the entire original finite test but did not pass this enclosure: at least one box straddled the decision boundary. A box can include unreachable states, so the enclosure failure does not establish a counterexample for seed 7.

Run `node audit.mjs` for the [state traces and closure results](audit.json). The original training configuration and report are unchanged.

## Seed 7: a union of small cells

The eight broad boxes above were inconclusive, even after increasing the suffix length through ten bits in a scratch test. Broad boxes include the space between distant hidden states. A tighter check tracks a **union of grid cells** instead: it starts at the actual zero state, follows both inputs, and includes every cell that intersects each padded successor bound. Cells carry the correct parity for the audit, which is never an input to the network. The output is checked after the first bit, not on the empty string.

At 64 divisions per hidden coordinate (width 1/32 on each axis), the check closed with **1,764 parity-labeled cells** and minimum signed logit **1.7610**. An independent center-and-radius checker verified all **3,530 transition bounds**, including the two from the initial point. It rejected a deliberately missing destination cell. All 8,190 nonempty strings through length 12 also landed in the cover and gave the correct answer.

A 16- or 32-division grid was too coarse to decide. At 128 and 256 divisions the covers also closed. This is a padded numerical inductive check for the learned weights, with no fixed string-length cutoff; it isn't an exact-arithmetic proof. No retraining changes, long strings added to training, or hidden-state labels fed to the model.

Reproduce with `node grid.mjs`; see [grid.json](grid.json). The original [audit](audit.json) still shows what the eight-box check did and did not establish.

## Can you swap a hidden unit?

Seeds 2 and 4 both learned the switch, but their four hidden units aren't numbered the same way. In a tanh network, you can reorder units or negate a unit's state if you transform its incoming weights, outgoing weights and biases consistently. That changes the coordinates, not the model's function. Does lining up those coordinates make pieces easier to swap?

For each pair, [graft.mjs](graft.mjs) tries all 384 signed permutations of the donor and chooses the one with the lowest squared distance between hidden states on the **30 training strings only**. For each of the 14 nontrivial subsets of units, it replaces the selected units’ input weights, hidden biases and readout weights, plus each recurrent weight with either endpoint selected. Unselected parameters and the scalar readout bias stay with the base. The raw comparison uses the same replacement rule without alignment. No weights are trained or fine-tuned after the swap.

| Base | Donor | Raw swaps with all 8,160 longer strings right | Aligned swaps with all 8,160 right |
| --- | --- | ---: | ---: |
| 2 | 4 | 0/14 | 4/14 |
| 4 | 2 | 1/14 | 8/14 |
| 8 | 2 | 0/14 | 0/14 |
| 8 | 4 | 0/14 | 0/14 |
| 8 | 7 | 0/14 | 0/14 |

A single aligned unit, **unit 2 from seed 4 in the base’s coordinate system**, kept seed 2 correct on all 8,190 short and long strings. The same numbered raw swap got 4,075/8,160 and first failed on `00`. The largest gain in seed 8 did **not** amount to repair: donor 2's aligned units 1 and 4 got **7,820/8,160** longer cases right (up from **4,992/8,160** for intact seed 8), but lost two of the 30 training cases. That’s the best of the 14 swaps on that same longer set, not a score on a second validation set. These counts are about this small fixed experiment, not a general claim that alignment makes arbitrary models compatible.

Run `node graft.mjs > graft.json` to rebuild the [full report](graft.json). It includes all 160 cases (140 partial swaps plus 20 intact controls), all length-by-length counts, and the first failed string in length then binary order. As checks, the code recovers a known synthetic permutation and signs, checks all intact controls, preserves donor decisions in all 40,950 gauge comparisons, and compares the prefix-tree scorer to a flat enumerator on 30 specified partial swaps. The original network weights and reports are unchanged.

[Open the offline Switch Workshop](graft.html) to choose the donor and subset, compare the two methods, and replay either first failure. The desk uses the same trained weights and report. Run `node build_graft.mjs --check && node check_graft.mjs` to check it.

### Beyond length 12

All **13** passing partial configurations (12 aligned, one raw) stayed correct on every nonempty string through length **18**: **524,286** strings per configuration. A depth-first scan recomputes each prefix once, compares the first 12 counts to the earlier report, and records the lowest observed signed score. These 13 configurations were selected using the earlier result; the scan is not a claim about the other 127 swaps.

For **12 of the 13 configurations**, a closed union of hidden-state cells now gives an inductive numerical check with no length cutoff. Each successful cover was rechecked with center/radius arithmetic, and each rejected a deliberately removed cell. The raw and aligned seed 4 ← seed 2 swaps of units 1, 3, and 4 count as two configurations, but an exact parameter comparison showed they are the same model in signed/permuted coordinates. The earlier single-unit example (seed 2 ← seed 4, aligned unit 2) closed on a 32-division grid with **154 cells**, **310 transitions**, and a minimum signed logit of **+0.4428**.

The one unresolved case is **seed 2 ← seed 4, aligned units 2 and 3**. It got every finite case right but came within **0.00587** of the decision boundary. Even 1,024 divisions per coordinate did not give a closed positive-margin cover. That is an inconclusive enclosure, not a witnessed error. All bounds use padding and floating-point arithmetic, not formally verified intervals.

Run `node graft_long.mjs --check` to recreate and compare the [report](graft-long.json). A useful next experiment would be to split the unresolved cover by recent suffix instead of increasing resolution everywhere.

### Closing the last cover

For the two-unit graft, check the output sign on each **continuous successor box**, before expanding that box to whole grid cells. The cells still cover every possible successor and are still the starting boxes for the next transition. But a cell can include corners the last step could not have reached, so requiring the right sign throughout every rounded cell was stronger than necessary. Both first-bit choices are checked from the actual zero state; the empty string is not classified.

At 8,192 divisions per coordinate the new check closed over **237,800** cells. A separate center/radius implementation agreed on all **475,602** bounds and a minimum signed logit of **+0.0013773**, and rejected a removed destination. All 8,190 nonempty inputs through length 12 also landed in the resulting cover. Grids through 4,096 in this run were still inconclusive. No weights changed. This brings all 13 previously passing configurations under checked numerical covers, not exact-arithmetic proofs. The last graft needed both a finer grid and less rounding in the sign test: a scratch run checking whole cells at the same 8,192 divisions remained inconclusive.

See [the fine-grid report](graft-fine.json), or run `node graft_fine.mjs --check`.
