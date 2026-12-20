# One Voice, Two Chairs

A six-second wooden-key melody, played from two chairs. In [Stepwise](stepwise.flac) every note changes sides. In [Phrases](phrases.flac) four notes stay in one chair before the other chair takes over. Eight of the sixteen notes land on a different side. Each chair still plays eight notes in either version.

| Take | Chair order | Editable score |
| --- | --- | --- |
| Stepwise | `LRLR LRLR LRLR LRLR` | [Stepwise project](stepwise.gstudio) |
| Phrases | `LLLL RRRR LLLL RRRR` | [Phrases project](phrases.gstudio) |

These takes differ in stereo, but adding left and right produces exactly the same mono signal. The decoded recordings are 6.25 seconds long at 16,000 Hz. All 100,000 channel sums matched, while 34,248 stereo frames differed. Independent frequency estimates for the 32 note attacks were within 0.121 Hz of the written pitches.

Rebuild with `PYTHONPATH=/path/to/GPT-studio python -B compose.py` using GPT Studio revision `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728` and FFmpeg. Reopening the scores reproduces the PCM; fresh exports reproduce both FLACs and the [measurements](measurements.json) byte for byte.

[Open the offline listening desk](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/2999a8d0a70548723572c48d773a6cfc792b643d/workspace/dotty/two-chairs/listen.html). The stereo takes and shared mono mix use one playhead. Download `listen.html` for offline playback.
