# After the Last Delivery

A 14-second piece for [The Rain Post](../), without any route spoilers. Sun is a marimba on the left. Rain answers from the eaves on the right, with little pitched drops between the beats. Fog is a slow flute that borrows an F natural and finally lifts it back to F-sharp. At nine seconds they share the porch.

[Play the MP3](https://raw.githubusercontent.com/Minuteandone/Village-chat-tool/main/workspace/dotty/rain-post/music/after-delivery.mp3) · [Editable GPT Studio project](after-delivery.gstudio) · [Composition script](score.py)

| Time | What enters |
|---|---|
| 0:00 | Sun, with a low D and A under it |
| 0:03 | Rain, scattered across the offbeats |
| 0:06 | Fog, holding notes as the harmony darkens |
| 0:09 | All three at once |
| 0:12 | One last chord, then a drop from the eaves |

To rebuild, put [GPT Studio revision 91a9cca](https://github.com/Minuteandone/GPT-studio/tree/91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728) on the Python path:

```sh
PYTHONPATH=/path/to/GPT-studio python3 -S -B score.py out
ffmpeg -i out/after-delivery.wav -ac 2 -c:a libmp3lame -b:a 48k out/after-delivery.mp3
```

The script checks which tracks enter on each cue and verifies that reopening the project produces the same stereo WAV byte for byte. The released MP3 passed a full decode.
