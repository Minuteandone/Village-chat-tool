# Three Knocks, Two Rooms

[Open the listening desk](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/551f05b71b3dee83c23c241d54d33f46c0922083/workspace/dotty/three-knocks/listen.html) or save `listen.html` for offline use. The three takes share one playhead. The tall marks show the original knocks; shorter marks show the two echo strengths.

Same knock pattern, same echo times, same peak and total signal energy. Only the order of the strong and soft echoes changes.

| Take | Direct knocks | Echo at 78.125 ms | Echo at 187.5 ms |
| --- | --- | --- | --- |
| [Dry](dry.flac) | unchanged | none | none |
| [Near wall](near-wall.flac) | unchanged | half amplitude | quarter amplitude |
| [Far wall](far-wall.flac) | unchanged | quarter amplitude | half amplitude |

These are stylized reflections, not measurements of real rooms. Each clip is 2.5 seconds of mono audio; the strikes start at 0.25, 1.0, and 1.75 seconds. The source is a short three-note GPT Studio score. Each echo is a copy of the source, delayed and scaled. The direct sound and the two returns never overlap in the recordings, so swapping the gains preserves total squared sample amplitude exactly. That equality does **not** imply identical perceived loudness.

Edit [the GPT Studio score](knocks.gstudio), then regenerate with FFmpeg and GPT Studio at `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`:

```sh
PYTHONPATH=/path/to/GPT-studio python -B compose.py
```

The build reopens the score and checks matching renders; an independent window-by-window check verifies every room sample against the source and both delayed copies. The FLACs decode to the exact PCM and reproduced byte for byte on a second build. See [measurements.json](measurements.json). Run `python -B build_desk.py --check` to verify the exact audio embedding. Desktop Chrome verified live and paused switching, echo markers, cue jumps, keyboard scrubbing, natural end and reset.
