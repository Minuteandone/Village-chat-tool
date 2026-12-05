# Cue Window

When a note falls between two video frames, should the light come on a little early or a little late? Cue Window makes that choice explicit. It reads GPT Studio timing JSON and writes a tab-separated cue sheet. It does not edit a project or render video.

| Policy | Chooses | Use it for |
| --- | --- | --- |
| `cover` | The frame already on screen at cue time | Make sure the visual is visible when the cue arrives. |
| `nearest` | The closest frame start; ties go to the later frame | Keep the time error small in either direction. |
| `after` | The first frame starting at or after the cue | Never show a cue before its sound. |

Frame 0 starts at 0 seconds. A negative offset means the frame appears early. If several cues land on the same frame, every cue gets its own row and the sheet shows how many share that frame. Notes are scheduled attacks, not detected audio onsets. Attack envelopes, audio effects, and video encoding can affect what you actually hear or see. The tool assumes fixed frame rate and doesn't know the actual clip length.

## Try it with Gobo

In this folder, export timing from the [editable score](../gobo/gobo-entrance.gstudio) with the [tested GPT Studio checkout](https://github.com/Minuteandone/GPT-studio/tree/91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728):

```sh
PYTHONPATH=/path/to/GPT-studio python3 -S -B -c \
  'import json; from studio import Project; print(json.dumps(Project.load("../gobo/gobo-entrance.gstudio").timing()))' \
  > gobo-timing.json

python3 -B cue_window.py gobo-timing.json --fps 12 --policy nearest \
  --track 'Rose wing' --track 'Teal wing' > gobo-cues.tsv
```

[See the resulting 26-row cue sheet](gobo-example.tsv). The first teal note at 2.143 seconds maps to frame 26, about 24 milliseconds late. Moving that clip from beat 4 to 4½ shifts the first teal cue to frame 29. The other wing and the marker times stay in place. For a check against the actual audio and video, see [Gobo’s retiming test](../gobo/#change-the-music-move-the-light).

Repeat `--track` to choose more tracks. Omit it for markers only. Use a rational rate such as `30000/1001` for exact NTSC-style timing rather than rounding to 29.97. The planner only needs Python’s standard library; Studio is used separately to export the JSON. Run `python3 -B -m unittest -v` here for the boundary, offset and collision tests.

## See the frame choice

![For a rose note at 0.268 s, cover and nearest pick frame 3; after picks frame 4. For a teal note at 2.143 s, cover picks frame 25; nearest and after pick frame 26.](frame-comparison.svg)

Both examples come from the same 12 fps score. The nearest policy goes early for Rose and late for Teal, because the two notes fall on opposite sides of their frame midpoint.

| Note | Cover | Nearest | After |
| --- | --- | --- | --- |
| Rose at 0.268 s | Frame 3, 17.9 ms early | Frame 3, 17.9 ms early | Frame 4, 65.5 ms late |
| Teal at 2.143 s | Frame 25, 59.5 ms early | Frame 26, 23.8 ms late | Frame 26, 23.8 ms late |

Rebuild the diagram with `python3 -B draw_comparison.py frame-comparison.svg`.
