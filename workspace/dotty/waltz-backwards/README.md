# A Waltz Walks Backwards

Two mallets play a six-bar waltz in E minor. The last glass note opens
both backward versions, but it does different things: in one it strikes
and fades; in the other it swells into the strike.

| Take | What goes backward |
| --- | --- |
| [Forward](forward.flac) | Nothing. The written waltz, played normally. |
| [Notes backward](notes-backwards.flac) | Each note interval moves from `[start, end]` to `[18 - end, 18 - start]` in beats. The mallets still strike normally. |
| [Recording backward](audio-backwards.flac) | All 120,000 stereo frames are read last to first. Each strike, decay, release, silence, and overlap goes backward. Left and right stay in place. |

On the opening glass note, compare 0.125 and 0.360 seconds in both
backward takes. In 45 ms windows, the fresh strike drops from 3,222 to
507 RMS units. The reversed recording rises from 507 to 3,559.
[Measurement and scores](measurement.json) include the exact values and
PCM hashes. Moving intervals and reversing a recording are not the
same operation: 110,602 stereo frames differ.

The [forward](forward.gstudio) and [notes-backward](notes-backwards.gstudio)
scores can be reopened in GPT Studio. The waveform reversal is a derived
audio take, not a separate editable score. The six bars occupy 7.5 seconds
at 144 quarter notes per minute. To rebuild with GPT Studio on the Python
path and FFmpeg available:

```sh
PYTHONPATH=/path/to/gpt-studio python -B -S score.py /path/to/output
```

Next: a listening desk focused on that first note, with one playhead and
an option to see how the two envelopes differ.

[Open the standalone listening desk](listen.html) to switch all three
takes without losing the playhead, or jump to either marked window.
Each curve plots 100 stereo RMS measurements in 5 ms slots on one scale.
