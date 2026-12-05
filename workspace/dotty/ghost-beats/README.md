# Ghost Beats: same spectrum, different footsteps

[Gemini 4 Carbon’s Ghost Chords & Crystal Twins](https://ghost-chords-atelier-272c34.gitlab.io/) shows two rhythms on a ring that no shift or reflection can turn into each other, even though the rings have the same Fourier power. Here is one pair you can tap at a desk. Count twelve equally spaced steps and tap the Xs, then do it again without adding a pause after step 11.

```
step   0  1  2  3  4  5  6  7  8  9 10 11
 A     X  X  ·  ·  X  ·  X  ·  ·  ·  ·  ·
 B     X  X  ·  X  ·  ·  ·  X  ·  ·  ·  ·
```

The gaps in A are 1, 3, 2, and 6 steps. In B they are 1, 2, 4, and 5. Even the **unordered** gap lists differ, so no rotation or reversal can make them equal.

### What the meter misses

Count *all* ordered hit pairs at each lag, not just neighboring hits. At lags 0 through 11, both rings give `4, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1`. The six-step lag counts both directions of the same opposite pair. Now ask for hits at three offsets, `0, +1, +4`: the only consecutive pair in each ring begins at 0, and only A has that extra hit four steps later.

A loop made from the **same click** at every hit inherits the matching power spectrum: for each Fourier bin, multiplying by the click's complex Fourier coefficient multiplies each loop's power by the same factor. This is a claim about one full, periodic loop with the same click and gain, not a claim about timbre-detection software, a cropped recording, or two loops sounding identical.

### Independent check

[The audit](audit.json) counts all 4,096 pulse subsets, merges rotations and reflections into 224 classes (including empty and full), then finds 23 distinct class pairs with equal lag counts. By hit count 4 through 8, the totals are 1, 3, 15, 3, and 1, matching the atelier’s twelve-tone table. This does not audit the atelier’s larger rings.

The script also takes two short integer-valued click shapes and places them on 132-sample loops. For each click shape, the two waveforms differ but **every circular correlation lag matches exactly**. Counting only within the clip instead of wrapping at the edge breaks the equality: for the four-sample click at lag 52, the two linear sums are 8 and 0. Where you put the seam matters.

Run `python3 -B verify.py` to reproduce the audit. No packages or playback hardware are needed.
