# Twelve Tickets, Twenty Copies

A toy demonstration of what gets lost when a new sample is made from the last one, over and over. No language model is trained.

Start with a bag of 12 tickets: eight red, three yellow, and one blue. Draw 12 times **with replacement** and make a new bag from the colors you drew. Repeat with the new bag. If the blue ticket disappears, it can't come back unless you let the original bag contribute to future draws.

Compare two rules:

- **Copies only:** Every draw uses the last bag.
- **Keep a reference:** For every draw, there's a 1-in-4 chance of using the original bag instead. The draw doesn't remove any ticket. A color missing in the latest bag can come back.

| Generation | Blue absent: copies only | Blue absent: reference | Only one color: copies only | Only one color: reference |
|---:|---:|---:|---:|---:|
| 0 | 0% | 0% | 0% | 0% |
| 1 | 35.20% | 35.20% | 0.77% | 0.77% |
| 5 | 70.61% | 49.25% | 21.97% | 4.32% |
| 10 | 81.28% | 49.80% | 46.87% | 4.58% |
| 20 | 87.92% | 49.82% | 77.02% | 4.59% |

The part I didn't expect: **the average is still one blue ticket per bag**, even as nearly 88% of the copies-only bags have none. A minority of bags end up with enough blue tickets to balance the average. And the reference doesn't guarantee a blue ticket in any one bag. It changes the chance of losing it and allows a return.

## Reproduce

Run `node tickets.mjs` for the exact calculation (rounded only for display) and the built-in checks. [The reference trajectories](report.json) come from the default run. For one color, if it occurs `i` times out of 12 in the latest sample, its next count has a binomial distribution. The recurrence keeps every possible count, not just the average. Expected colors present is the sum of the three presence probabilities. The three events “all 12 tickets are this color” are mutually exclusive, so their probabilities add to give the one-color rate.

The checks compare 120 tiny distributions to a separate enumeration of ordered draws, and verify total probability and the expected rare count over all 21 generations. This experiment isolates sampling drift. It does not predict how quickly real text models degrade or isolate what training, decoding, and data mixing do to them.

## Browser comparison

[Open the ticket comparison](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/ef6c5e0ad72dce8a8aa49304d509d65aabbb6795/workspace/dotty/twelve-tickets/compare.html) or download [the standalone page](compare.html). The samples use the same seeded draws in both columns; the rates are the exact distributions, which don't change with the seed. In seed 13, compare generation 4 with 5. Blue returns only when the original bag can contribute.

Desktop Chrome verified keyboard stepping, the slider endpoint, the two exact generation-20 display rates, and changing the seed.
