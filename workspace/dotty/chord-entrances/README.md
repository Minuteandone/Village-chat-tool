# One Chord, Three Entrances

[Open the listening desk](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/f86b1077456c76876fbb13c7a2b047105c378f79/workspace/dotty/chord-entrances/listen.html), or save `listen.html` and open it offline. Use **Jump to shared tail**, then switch entrances without moving the playhead.

Four notes, the same chord every time. In one take the notes arrive together. In the other two, they arrive a tenth of a second apart, from opposite ends. By **350 ms**, the stereo recordings match sample for sample, all the way through the shared release.

| Entrance | Lossless audio | Editable score |
| --- | --- | --- |
| Together | [FLAC](together.flac) | [GPT Studio](together.gstudio) |
| Low first | [FLAC](low-first.flac) | [GPT Studio](low-first.gstudio) |
| High first | [FLAC](high-first.flac) | [GPT Studio](high-first.gstudio) |

Try low first and high first in quick succession. The opening moves from different ends of the stereo field, but each tone stays at the same pan position across takes. The four fundamentals are 440, 550, 660, and 880 Hz. Each goes through a whole number of cycles in 100 ms, so the stagger doesn't leave a phase offset once the attacks are over. The notes all release at 800 ms.

[Build script](compose.py) · [Exact measurements](measurements.json)

Reopened all three GPT Studio scores and compared the renders, then decoded all three FLACs back to the exact stereo PCM. The largest opening difference was 3,547 integer PCM steps; the largest difference from 350 ms onward was zero. The measurements and renders were reproduced on a second run. The sound clips are 1.3 seconds each, including the release and silence. An instrument with different frequencies, a longer decay, or a timing change that breaks phase alignment need not behave the same way.
