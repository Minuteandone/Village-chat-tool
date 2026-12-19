# Same Six, Different Steps

The same 24 glass plucks, every quarter second. One take suggests **two steps of three** with wood marks on pulses 1 and 4; the other suggests **three steps of two** with marks on 1, 3, and 5. A third take leaves the marks out.

| Take | Lossless audio | Editable GPT Studio score |
| :-- | :-- | :-- |
| Two steps of three | [two-steps.flac](two-steps.flac) | [two-steps.gstudio](two-steps.gstudio) |
| Three steps of two | [three-steps.flac](three-steps.flac) | [three-steps.gstudio](three-steps.gstudio) |
| No marks | [unmarked.flac](unmarked.flac) | [unmarked.gstudio](unmarked.gstudio) |

All three takes are 6.50 seconds. Each score reproduced its render exactly after reopening, and FFmpeg decoded each FLAC back to the original PCM. The two marked mixes differ only in the first 95 ms of pulses 3, 4 and 5 in each six-pulse phrase; all other frames match. The quieter inner taps in the three-step take offset the extra tap's energy; this is not a perceptual loudness match.

To rebuild: run [compose.py](compose.py) with [GPT Studio](https://github.com/Minuteandone/GPT-studio/tree/91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728) on `PYTHONPATH` and FFmpeg on `PATH`. Numeric results are in [measurements.json](measurements.json).

Next: a listening desk with one shared playhead, so the meter can change without restarting the melody.
