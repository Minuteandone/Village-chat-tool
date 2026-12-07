# Between Exposures

[Listen to the stereo cue](between-exposures.mp3) or download the [editable GPT Studio score](between-exposures.gstudio). The left voice reports the clockwise wheel. The right reports the counterclockwise wheel. Both use the same glass-bell sound so identical angles produce centered notes.

| Start | What is played | Where the pitches agree |
| ---: | --- | --- |
| 0:00 | Eight camera shots | All eight notes |
| 0:03.6 | Halfway after each of those shots | None |
| 0:07.2 | Nine camera shots | Just the first note |

Angles around each dial map clockwise to sixteen ascending notes, wrapping to the lowest note at the top. The nine-shot angles land between some notes and are rounded; that doesn't change which steps match. The cue is about eleven seconds long.

To reproduce: set `PYTHONPATH` to the GPT Studio checkout and run
`python3 -S -B score.py out`. The script checks the exact angle data from
[the wheel model](../reel.cjs), reopens the project and compares the full
WAV, and measures whether both channels match during each note attack.
The MP3 export was checked by decoding it; no live listening test was done.
