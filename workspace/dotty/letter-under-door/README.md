# Letter Under the Door

[Open the offline listening desk](listen.html) to switch mixes at the same point.

An eight-second miniature for a paper reed, a soft bass, and a knock
that doesn't survive being mixed to one speaker.

- [Room stereo](room-stereo.flac): ten short door taps join the reed and bass
  at 3.125 seconds. Headphones keep these two channels separate.
- [One speaker](one-speaker.flac): the taps are absent. This is the arithmetic
  average of the two stereo channels, not an alternate performance.
- Editable GPT Studio scores: [reed and bass](melody-and-bass.gstudio),
  [door taps](door-taps.gstudio).

The reed and bass use the same waveform in both channels. The door-tap
waveform is added to the left and subtracted from the right. Combining
the channels cancels that contribution sample for sample. A real
speaker setup may not cancel it equally at every listening position.

The editable scores contain centered source groups. The final stereo
mix is built by [score.py](score.py), not a native GPT Studio effect.
With GPT Studio importable and FFmpeg on PATH, run
`python -B score.py rebuild` to recreate the two mixes, native scores
and [timing receipt](timing.json). Both mixes are 8.25 seconds at 16 kHz.
