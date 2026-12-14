# The Switch That Forgot the First Bit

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
