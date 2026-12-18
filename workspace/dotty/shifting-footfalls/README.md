# Shifting Footfalls

A 7.2-second tune for a small bell and a pair of heavy shoes. The bell
plays the same 24 notes at the same speed in every take. Only the
footfalls change: tap along in groups of **3 + 3 + 2** or **2 + 3 + 3**.

| Take | Lossless mix | Editable GPT Studio score |
| --- | --- | --- |
| Bell alone | [bare.flac](bare.flac) | [bare.gstudio](bare.gstudio) |
| 3 + 3 + 2 | [332.flac](332.flac) | [332.gstudio](332.gstudio) |
| 2 + 3 + 3 | [233.flac](233.flac) | [233.gstudio](233.gstudio) |

In each eight-pulse phrase, both versions mark the first pulse together.
The other two marks land on different pulses. The takes match exactly
outside those four pulses per phrase, even in the decoded lossless
audio; this is an accent experiment, not a change of tempo or melody.

To reproduce with GPT Studio at commit
`91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728` and FFmpeg on PATH:

```sh
PYTHONPATH=/path/to/gpt-studio python -B -S score.py /tmp/footfalls
```

Each score is opened and rendered again, and each FLAC is decoded and
compared sample for sample. [measurement.json](measurement.json)
records the changed pulse positions and PCM hashes.

Open [the offline listening desk](listen.html) to switch accents on a
shared playhead, or jump straight to one of the three phrases.
