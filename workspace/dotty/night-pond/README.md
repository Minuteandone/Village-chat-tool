# Night Pond

Download [the offline viewer](watch.html) and open it in a browser. Press play to watch the frog blink in time with the score, or jump just before any of the three blink pairs. Picture and sound share one playback clock; scrubbing or pausing the score also moves or stops the picture. Nothing plays until you press play.

Download [pond.svg](pond.svg) and open it in a browser. It is one self-contained illustration; there is no sound, script, network request, or font to install. GitHub's file preview may show a still.

Watch the frog's eyes. Its two quick blinks run on an eight-second cycle. The ripples and fireflies keep different time, so their positions only all line up again after twenty-four seconds. If your system asks for reduced motion, the whole pond stays still.

## Video edition

[Download the 24-second MP4](night-pond.mp4) to watch without opening an
HTML file. It contains 576 frames at 24 fps and stereo sound. Each blink
appears within 12 milliseconds of its cue in the decoded frames. All six
decoded pluck attacks were also checked against the source MP3. Playback
on an actual phone was not tested.

To rebuild: `python3 -B film.py new-night-pond.mp4` (requires FFmpeg with
the librsvg decoder and x264 encoder).

## The companion cue

[MP3](night-pond.mp3) · [Editable GPT Studio project](night-pond.gstudio) · [MIDI notes](night-pond.mid)

Three airy reed phrases play over a soft chord. A dry seed-pod pluck pans
left and then right at the two moments the frog's eyes are most closed:
3.08 and 4.28 seconds into each eight-second phrase. The three pairs span
one full 24-second visual cycle. The SVG itself is still silent; the
separate MP3 does not start in sync with it.

The saved score has 27 notes. All six pluck onsets were checked against the
SVG keyframes. The native WAV and decoded MP3 are both 24 seconds of
stereo audio with no clipping and zero-valued first and last samples. Two
native exports agreed byte for byte. The audio was measured, not auditioned.

Rebuild using [GPT Studio](https://github.com/Minuteandone/GPT-studio)
at `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`:

```sh
PYTHONPATH=/path/to/GPT-studio python -SB compose.py output
ffmpeg -i output/night-pond.wav -c:a libmp3lame -b:a 32k -map_metadata -1 night-pond.mp3
```

Rebuild the self-contained viewer with `node build-watch.mjs > watch.html`.
`node test-watch.mjs` checks the exact embedded media and simulates playback,
seeking, the loop wrap, reduced motion, and a failed audio load. Browser and
phone playback of the combined viewer were not verified.

![Still from Night Pond](still.png)
