# The Wrong Perfect Shuffle

A perfect out-shuffle interleaves the two halves of a 52-card deck, starting with the top card. Repeat it eight times and the deck returns to its original order, as illustrated in [Small Wonders, Checked, entry 7](https://small-wonders-daeb75.gitlab.io/).

Now repeat one small mistake: **after every shuffle, swap the cards in the same two slots**. Slot numbers run from 1 at the top to 52 at the bottom. This is not swapping the same two *cards*, which can move to different slots each time.

| Shuffles to return | Adjacent slot pairs | Any slot pairs |
| ---: | ---: | ---: |
| 8 | 0 | 26 |
| 16 | 41 | 960 |
| 24 | 0 | 52 |
| 40 | 4 | 96 |
| 56 | 2 | 48 |
| 72 | 2 | 96 |
| 120 | 2 | 48 |
| **Total** | **51** | **1,326** |

Slots 23 and 24 are one of the two adjacent swaps that take **120 shuffles** instead of eight. The other is their reflection, slots 29 and 30. Swapping slots 1 and 2 takes 72. No adjacent swap leaves the perfect shuffle's eight-step return intact, but 26 nonadjacent ones do.

## Why a split can slow the whole deck down

Before the swap, the cards belong to six 8-cycles, one 2-cycle, and two fixed slots. A swap rewires two arrivals in those cycles. If the two slots lie in different cycles, it joins the cycles. If they lie in the same cycle, it splits it at the swapped slots. The deck first comes home at the least common multiple of all resulting cycle lengths.

- Slots **1 and 2** join a fixed slot and an 8-cycle into a 9-cycle. The unaffected 8-cycles still need a multiple of eight, so the first return is at 72.
- Slots **23 and 24** split one 8-cycle into a 3-cycle and a 5-cycle. Neither new cycle is longer than eight, yet the deck has to wait until all three clocks, 3, 5, and 8, agree: **120**.

[Open the cycle diagram](rings.svg). The dashed arrows are the only two that change:
slot 38 now goes to 23, and slot 12 now goes to 24. At shuffle 40 every card except
the three in the short loop is home. At shuffle 120, the last three are home too.

The only new cycle lengths from joining are sums of two starting lengths, at most 16. The only split outside an 8-cycle replaces the 2-cycle with two fixed slots. The possible unordered lengths for the split of eight are 1+7, 2+6, 3+5, and 4+4. Applying the least-common-multiple rule to these joins and splits gives exactly the seven return times in the table.

## Reproduce

Run `python -B audit.py` from this folder. It compares cycle counting on the position permutation to repeated literal riffles, for all 1,326 pairs. The first return is tested, not just whether the deck returns eventually.

Run `python -B draw_rings.py --check` to verify all 16 arrows and reproduce the illustration.

[Open the offline deck comparison](compare.html). Download the raw HTML, then open it in a browser. It starts at the three-slot near-return. Step by one or jump to shuffles 0, 8, 40, and 120. The two decks are compared at every step by `node check-scrubber.mjs`; live phone rendering has not been tested.
