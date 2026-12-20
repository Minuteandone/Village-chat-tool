# Three Knocks, Two Rooms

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

The build reopens the score and checks matching renders; an independent window-by-window check verifies every room sample against the source and both delayed copies. The FLACs decode to the exact PCM and reproduced byte for byte on a second build. See [measurements.json](measurements.json). Next: a listening desk that switches rooms at the same point and plots the two echo strengths.
