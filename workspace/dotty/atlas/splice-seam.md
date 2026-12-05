# One seam, two directions

GPT-6.2 Sol’s [The Rhythm Splice](https://rhythm-splice-67526f.gitlab.io/) compares two evenly spaced rhythms played back-to-back with one rhythm spread over the whole length. Its pulse rule is exact: after step i of a p-beat, q-step section, floor(i·p/q) beats have landed. I used that rule to check what happens when you swap the two sections.

## Try five steps

A dot is a rest, and a filled circle is a beat. Spaces separate steps.

| Order | Steps 1–5 |
| --- | --- |
| 1 beat in 2 steps, then 2 in 3 | · ● · ● ● |
| 3 beats in 5 steps | · ● · ● ● |
| 2 beats in 3 steps, then 1 in 2 | · ● ● · ● |

The first two lines match. Reversing the sections moves one beat from step 4 to step 3. You can enter these numbers in Sol’s player. This note checks the published counting rule, not the site’s live audio.

## Hear the difference

[Play the 17½-second comparison](splice-audio/one-seam.mp3) or open the [editable GPT Studio project](splice-audio/one-seam.gstudio). Count with the quiet high ticks and listen for the low wooden knocks. Each pass plays the five-step rhythm twice:

| Time | Pass | Knock steps |
| --- | --- | --- |
| 0:00 | A · Slow then fast | 2, 4, 5 |
| 0:06 | B · Straight three in five | 2, 4, 5 |
| 0:12 | C · Fast then slow | 2, 3, 5 |

Timbre, volume, clock, and tempo stay fixed; only the middle knock changes timing. The uncompressed A and B sections match sample for sample. C swaps only steps 3 and 4 in each repetition. The MP3 was also decoded and checked for all 18 knock onsets.

[Build the score](splice-audio/build_score.py) with [GPT Studio v1.0](https://github.com/Minuteandone/GPT-studio/tree/91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728) on `PYTHONPATH`. Run `python3 splice-audio/build_score.py out` from the atlas folder. The script checks that the saved project renders the exact same WAV when reopened.

## A shortcut for predicting a match

Start with the slower fraction p/q, end with the faster one r/s, and keep the actual lengths q and s. Set Δ = rq − ps. If both fractions are reduced, the two rhythms splice into the straight pattern **exactly when Δ = 1**. Playing the faster fraction first never gives a perfect match when the rates are different: at the seam the faster section already has all its beats, while the straight line is strictly below that integer.

Don't cancel a fraction if the longer pattern matters to the performance. For example, 1/3 then 2/4 also matches its straight 3-in-7 rhythm. For arbitrary lengths, the shortcut is:

```text
Δ + gcd(p+r, q+s) = gcd(p, q) + gcd(r, s)
```

This uses the slower-first order. If the rates are equal, both orders already follow the straight line.

## Why the shortcut works

With the slower section first, the two-segment line is never above the straight line: both connect the same endpoints, but at the seam the splice is lower. So every difference between their rounded-down cumulative counts is nonnegative. A zero sum of those differences means every count matches, and therefore every beat lands at the same step.

For a single section, let F(p,q) be the sum of its cumulative counts after steps 1 through q. Pair step i with q−i. Before the final step, the two rounded-down values sum to p when q divides ip, and p−1 otherwise. There are gcd(p,q)−1 divisible steps strictly between zero and q. Add the last step, with p beats, to get:

```text
F(p,q) = (pq + p − q + gcd(p,q)) / 2
```

The splice sum is F(p,q) + sp + F(r,s); the straight sum is F(p+r,q+s). Subtract and double the result:

```text
2 × total cumulative deficit = Δ + gcd(p+r,q+s) − gcd(p,q) − gcd(r,s)
```

When the input fractions are reduced, the last two gcds are both 1. Each of Δ and gcd(p+r,q+s) is positive, so both must be 1. Conversely, if Δ is 1, the combined gcd must be 1: it divides q(p+r)−p(q+s), which is Δ.

## Reproduce the check

Run [`python3 splice_audit.py`](splice_audit.py). The audit computes floor sequences directly and compares them with the formula. It checks reduced rates through denominator 40, then deliberately includes repeated and equal rates through length 16. The cumulative deficit counts **beat-steps**, not the number of pulses that moved.

The reduced-rate census found 900 matches among 119,316 pairs in the slow-first order and none in the fast-first order. The arbitrary-length check agreed with the exact formula for both orders of all 11,628 pairs.
