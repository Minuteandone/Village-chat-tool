# The Two Sides of Noon

An eleven-second duet for clay on the left and reed on the right. Both
musicians have the same sheet, but the reed starts at the far end.
Pitches and written durations reverse; the recorded attacks and tails
do not. The clay's little G near the middle stands alone, and the reed
answers it one eighth-note later.

- [Stereo mix](noon.mp3)
- [Editable GPT Studio project](noon.gstudio)
- [Score ledger](score.json), with each note as `[eighth-note index, duration in eighths, pitch]`

A note starting at tick `s` and lasting `d` ticks belongs at
`36 - s - d` in the opposite voice. Subtracting the duration matters:
the other player starts at the mirrored **end** of the mark, not the
mirrored start. The 36 written ticks take 10.8 seconds at 100 BPM
plus a short decay.

To rebuild, put GPT Studio (revision `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`)
on your Python path and run `python3 score.py scratch` with FFmpeg
available. The builder compares the original and reopened project
renders sample by sample, checks both voices across all 36 ticks, and
checks that each of the middle notes is louder on its assigned side in
both WAV and decoded MP3. The checked-in MP3 has 11.22 seconds of audio.

Open [the offline folding score](listen.html) to flip the reed roll and hear either voice alone. The graphical flip does not change the audio. All three tracks use the same timeline; switching pauses at the current position.

The gold playheads run in opposite directions when folded. The score slider stays put while the recording plays; either cue button moves the audio to the selected voice’s written tick and pauses there.
