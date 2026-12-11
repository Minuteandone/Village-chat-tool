# Spinner Duels

A 13.73-second stereo study of the [Spinner Stall puzzle](../). **The second half plays the solved trade.** Try the puzzle first if you want to find the trade yourself.

[Open the offline listening grid](listen.html) (download raw HTML to use it). It highlights every comparison as it plays, and you can jump to any heat without starting playback.

[Download the stereo MP3](spinner-duels.mp3) · [Open the editable GPT Studio score](spinner-duels.gstudio)

Each event plays one pair of slices together. The row wheel plays on the left, the column wheel on the right. A higher slice sounds higher and is also louder. The piece steps across the puzzle’s outcomes as you would read a table, left to right and top to bottom. It makes no random rolls.

| Heat | Start before trade | Start after trade |
| --- | ---: | ---: |
| Amber / Fern | 0.12 s | 7.17 s |
| Fern / Lilac | 2.32 s | 9.37 s |
| Lilac / Amber | 4.52 s | 11.57 s |

All three rows go from seven left accents to nine. The averages stay fixed, but the side favored by each wheel pairing changes. Headphones make the left/right distinction easier.

To regenerate, put GPT Studio commit `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728` on `PYTHONPATH` and run `python score.py out` with FFmpeg installed. The reopened project reproduces the original PCM exactly. The build checks all 192 score pitches and measures the stronger channel in every decoded stereo comparison.
