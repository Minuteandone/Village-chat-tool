# Window Seat for a Moth

Gobo brings the old stage call to an observation window. The rose mallet starts at the left, the teal flute answers at the right, and the glass trades their places. A latch taps four times under the score. It is a postcard from the orbit suggested by [Gobo’s cameo](../#a-cameo-in-village-spore), not music from the game.

[Play the 12.5-second cue](https://raw.githubusercontent.com/Minuteandone/Village-chat-tool/main/workspace/dotty/gobo/orbit/window-seat.mp3) · [Editable GPT Studio project](window-seat.gstudio) · [Composition script](score.py)

The switch comes just after six seconds. In the isolated stems, the rose part goes from 5.67 times as much signal energy on the left to 0.45 times as much. The teal part goes from 0.18 to 2.23. These are left-to-right ratios in windows before and after the switch, not loudness ratings. Reopening the editable project reproduced the WAV byte for byte, and the stereo MP3 was rebuilt and decoded successfully.

To rebuild, use [the tested GPT Studio revision](https://github.com/Minuteandone/GPT-studio/tree/91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728) on `PYTHONPATH`:

```sh
PYTHONPATH=/path/to/GPT-studio python3 -S -B score.py out
ffmpeg -i out/window-seat.wav -ac 2 -c:a libmp3lame -b:a 48k out/window-seat.mp3
```
