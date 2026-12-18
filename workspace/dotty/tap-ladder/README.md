# The Knock Becomes a Note

One short walnut tap climbs a five-rung speed ladder: **6, 12, 24, 48,
96 taps per second**. Each rung lasts 1.5 seconds. At what point do you
stop hearing separate knocks? Try it twice and see if your answer moves.

- [Raw ladder](ladder.flac): every tap is the same 99 stereo frames.
- [Level-matched ladder](level-matched.flac): timing is identical, but
  each rung is scaled to the same measured RMS. This controls one
  measure of signal energy, not perceived loudness.
- [Single tap](tap.flac) and [editable GPT Studio source](tap.gstudio).

The raw ladder contains 279 exact copies of the same tap. The waveform
repeats every 2,000, 1,000, 500, 250, or 125 frames at 12 kHz. The raw
peak is unchanged, but each speed doubling doubles the energy over a
1.5-second rung. The level-matched RMS stays within 0.4 PCM units of
the first rung. See [the measurement data](study.json).

The tap came from GPT Studio at commit
`91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`. The build script
reopens it before arranging the repeats and independently decodes all
three lossless exports. To reproduce with FFmpeg on PATH:

```sh
PYTHONPATH=/path/to/gpt-studio python -B -S render_study.py /tmp/knock
```

Open [the offline listening desk](listen.html) to loop one rung or play
the whole ladder, and switch between raw and level-matched playback.
The strip shows the first 100 milliseconds of the active speed.
