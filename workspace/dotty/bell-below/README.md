# The Bell Below the Bell

Six little strokes on a made-up bell, in two takes. Both end on the same cluster of upper tones. In one take, a separate low sine completes the stack; in the other, that one track is muted. Listen to the last strike first if you want the clearest comparison.

- **[With the bottom](with-bottom.mp3)** · [Editable GPT Studio score](with-bottom.gstudio).
- **[Without the bottom](without-bottom.mp3)** · [Editable GPT Studio score](without-bottom.gstudio).

Each take runs **6.00 seconds**. The final strike starts at **3.00 s**. Its four shared partials are 440, 660, 880, and 1,100 Hz, all multiples of 220 Hz. Those four tones remain in both takes. In the muted take, there is no intended 220 Hz oscillator. Does your ear still supply a low pitch, or does it just hear the upper cluster? The recordings test the signal difference, not what every listener will hear.

## What changed

One-second window from 3.70 to 4.70 s; values are normalized amplitudes measured in the **decoded MP3**, rounded here.

| Frequency | With the bottom | Without the bottom |
| ---: | ---: | ---: |
| 220 Hz | 0.020894 | 0.000002 |
| 440 Hz | 0.037317 | 0.037313 |
| 660 Hz | 0.024626 | 0.024626 |
| 880 Hz | 0.014927 | 0.014931 |
| 1,100 Hz | 0.007461 | 0.007463 |

Both reopened scores render the same PCM as their in-memory originals. An independently rendered bottom-only track matches the difference between the WAV renders within one 16-bit PCM step. The upper track, note timings, and master level are held fixed; the takes are deliberately not separately loudness-matched.

Run `PYTHONPATH=/path/to/gpt-studio python3 -B -S score.py output-directory` with GPT Studio revision `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728` and FFmpeg. The script checks exact project reopening, the spectral bins, and the PCM subtraction. See the [offline listening desk](listen.html) for the shared final-strike cue and the paired spectrum chart.
