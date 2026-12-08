# Double Take

Two six-tap rhythms. Exactly the same whole-clip frequency magnitudes. Different timing.

```text
Tick  0 1 2 3 4 5 6 7 8 9 A B
A     ● ● ● · · · ● · ● · · ●
B     ● ● · · · · ● ● · ● · ●
```

A opens with three consecutive taps. B opens with only two, waits, then has another adjacent pair in the middle. Neither is the reverse of the other. There is no wrapping at the end: these are one-shot rhythms, not loops.

Write down the gap between each of the 15 possible pairs of hits and mix the slips. Both rhythms give `1,1,2,2,3,4,5,5,6,6,7,8,9,10,11`. In frequency analysis, every such pair contributes a cosine that depends on the gap, not on where the pair started. Squaring the whole-clip magnitude adds those cosine contributions and the six self-pairs; the result is identical at every frequency. Give each hit the same waveform and the equality still holds, as long as neither recording chops off a tail.

The **phase** (the part carrying timing information) differs. A spectrogram using short successive windows can also show the difference. This is not a claim that the two spectrograms are identical.

Run `python3 -B search.py` and `python3 -B -m unittest -q`. The search normalized the first tap to 0, ignored mirrored patterns, and checked the first **246** distinct six-tap patterns with spans from 5 through 11. The first match was at 11 ticks. A separate bit-mask enumeration verified the minimum and uniqueness there; direct transforms agreed at 256 frequencies.

Next: render dry taps using identical samples and compare the full exported audio, not just the onset patterns.
