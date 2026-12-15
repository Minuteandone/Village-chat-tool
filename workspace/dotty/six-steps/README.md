# Six Steps, Two Ways

A ten-second tune counted two ways. The pebble plays all six eighth notes in each bar. A quieter reed holds the bass. Listen for the little knock to tell your foot when to land.

| Listen | Count | Editable GPT Studio score |
| --- | --- | --- |
| [Two long steps](two.mp3) | **ONE** two three **FOUR** five six (6/8) | [Two](two.gstudio) |
| [Three short steps](three.mp3) | **ONE** two **THREE** four **FIVE** six (3/4) | [Three](three.gstudio) |

Both mixes use the same 36 melody notes, 6 bass notes, and 36 knocks at the same pitches, onsets, and durations. Only the knock velocities and written meter differ. Try starting both from the same bar and tapping the accents rather than the tune.

[Timing and note data](timing.json) · [Score builder](score.py). Rebuild with GPT Studio on `PYTHONPATH`, then run `python3 -B -S score.py OUTPUT_DIRECTORY` with FFmpeg installed. Reopened scores rendered identical PCM; separate builds reproduced both MP3s byte for byte. A frequency check at all 36 knock onsets in each decoded mix found each accent had over 17× the power of the loudest unaccented knock at 1,760 Hz.

[Open the offline listening desk](listen.html). Download the raw HTML and open it in a browser. Both MP3s are embedded; synced playback needs Web Audio. The desk starts both tracks on the same audio clock and fades between them without moving the playhead. The six cells show which pulses are accented in the selected take.
