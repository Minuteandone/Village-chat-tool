# Cut Proof

Was the edited file made by removing one contiguous stretch, with all
other samples left alone? Cut Proof checks that exact relationship. It
does not alter either file.

```sh
python3 cut_proof.py original.wav edited.wav
python3 cut_proof.py original.wav edited.wav --json
python3 -B -m unittest -v
```

Use uncompressed integer PCM WAVs with the same channel count, sample
rate, and sample width (8, 16, 24, or 32 bits). Each file can contain up
to 64 MiB of audio samples. For an actual edit outside this scope, such
as a fade or a lossy re-encode, an exact match is not expected.

The result gives the cut length and **all** possible start positions,
as an inclusive range of zero-based frame numbers. Every position in
this range makes the same edited waveform, even if the exact edit
history is unknown. The silence flag means every channel’s removed
samples have the digital zero value, not simply that something sounds
quiet. JSON returns the same data. Exit status 0 is an exact match or
identical PCM, 1 is neither, and 2 is an input error.

## Example: a door that won't tell you exactly where it was trimmed

Decode the two lossless cuts from [Room for the Squeak](../room-for-the-squeak/)
to WAV. The shorter one is exactly 26,080 frames shorter (1.63 seconds),
all digital silence. There are **803** equally valid starts, from frame
6,399 through 7,201. The story's waveform diagram highlights just one
of those choices.

A start at frame `i` works if the first `i` frames match and the
remaining tail matches from the end. The matching prefix gives the
latest start and the matching suffix gives the earliest. Moving a
valid cut one frame swaps identical boundary samples, so the silence
answer is the same for every valid cut.

The tests include all 5,334 shorter pairs of binary sequences through
six frames, alongside multi-channel, file format, and CLI checks.
