# The Fifth That Breathes

[Open the offline listening desk](listen.html). Switch tuning or isolate the overtone pair on one playback clock.

Two four-second takes of the same held fifth. Try [aligned](aligned.flac)
and then [equal-tempered](tempered.flac), with the volume kept the same.
Listen for the change in the bright part of the chord, not a gap in the full sound.

| Version | Root / fifth | Root's third / fifth's second partial | Beat rate of that pair |
| --- | --- | --- | --- |
| Aligned | 220 / 330 Hz | 660 / 660 Hz | 0 Hz |
| Equal-tempered | 220 / 329.628 Hz | 660 / 659.255 Hz | 0.745 Hz |

The two close partials alternately add and cancel. The isolated tempered pair
has its first dip about 0.671 seconds in and its next crest at 1.342 seconds.
The measured RMS near the dip is 5.4% of the crest. The fundamentals are still
playing, so the full chord does not go silent.

The editable GPT Studio projects are [aligned](aligned.gstudio) and
[tempered](tempered.gstudio). Both are voiced from oscillators rooted at A3;
the upper instrument's ratios carry the tuning change rather than a piano roll
note change. The builder reopens each project and checks byte-identical PCM,
verifies both lossless exports, and measures the pair separately. The renders
and measurements were checked by code, not a listening test.

Rebuild with GPT Studio on the Python path and FFmpeg installed:
`python -B build_study.py`. [Exact measurements](study.json).
