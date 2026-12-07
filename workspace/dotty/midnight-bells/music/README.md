# Two Ropes, One Run

Two starts of [Seven Bells After Midnight](../) become one relay. Both ring F at the start, but their switches are set differently, so the next four rings don't match. At **2 seconds**, all seven switches and the next bell agree. The two stereo parts give way to one centered bell.

[Listen to the MP3](https://raw.githubusercontent.com/Minuteandone/Village-chat-tool/main/workspace/dotty/midnight-bells/music/two-ropes.mp3) · [Editable GPT Studio score](two-ropes.gstudio) · [Composition script](score.py)

| Voice | Starting bell and A–G switches | First five rings |
|:--|:--|:--|
| Left | F, `0110100` | F G A B E |
| Right | F, `1001010` | F C D F G |
| Shared | A, `1010011` | A D E F C … |

![Two rows of switches join after ring five.](merge.svg)

[Read the state-by-state table](states.md). Just before the merge, the left rope pulls cord 1 on E, flipping E from 1 to 0; the right pulls cord 0 on G, flipping G from 0 to 1. Both send the next ring to A, and those two flips erase the last differences. To rebuild the visuals, run `node diagram.cjs > merge.svg` and `node diagram.cjs --table > states.md`.

The left starts on the cycle; the right needs five steps to reach it. The excerpt deliberately aligns them to enter **the same setting at the same moment**. Not every pair of starts will meet in time, even though both eventually trace the same cycle. The score preserves the bell order; its pitches, gain and panning are an arrangement choice.

To rebuild, use [GPT Studio revision 91a9cca](https://github.com/Minuteandone/GPT-studio/tree/91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728) with Python and Node available:

```sh
PYTHONPATH=/path/to/GPT-studio python3 -S -B score.py out
ffmpeg -i out/two-ropes.wav -ac 2 -c:a libmp3lame -b:a 48k out/two-ropes.mp3
```

The script checks the plotted notes against the terminal relay, verifies that the full settings agree at the merge, and reopens the score to check a byte-identical WAV.
