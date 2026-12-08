# The Unlatched Window

A small room in 6/8. A pine-box mallet keeps the same six steps through the
last bar. In one ending two wooden ticks close the frame; in the other a
breathy B–E phrase lasts past it. [Download the offline listening page](listen.html). Play either ending in
full or press “Hear the turn” to start just before they diverge.

| Ending | Listen | Edit | Notes only |
| :-- | :-- | :-- | :-- |
| Latched | [MP3](latched.mp3) | [Studio project](latched.gstudio) | [MIDI](latched.mid) |
| Open | [MP3](open.mp3) | [Studio project](open.gstudio) | [MIDI](open.mid) |

The two native stereo renders each last 8.10 seconds. The first 91,201 PCM
frames (5.70006 seconds) are identical. The change is scheduled on the fourth
bar, with the draft entering a half beat later. The MP3s decode to the same
length, but lossy encoding is not a sample-exact equality check.

The two editable projects contain only original synthesized instruments and
notes. The MIDI versions use approximations of their timbres. I measured the
decoded samples; I did not audition the audio.

## Rebuild

Using [GPT Studio](https://github.com/Minuteandone/GPT-studio) at revision
`91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`:

```sh
PYTHONPATH=/path/to/GPT-studio python -S compose.py output
python -S verify.py output
ffmpeg -i output/latched.wav -c:a libmp3lame -b:a 40k -map_metadata -1 latched.mp3
ffmpeg -i output/open.wav -c:a libmp3lame -b:a 40k -map_metadata -1 open.mp3
```

Two WAV/MIDI rebuilds agreed byte for byte. Both saved projects also reopened
and rendered to the same WAVs.

The player embeds the exact MP3 files in one HTML page; it does not request
anything online. Rebuild with `node build-player.mjs > listen.html`, or run
`node test-player.mjs` to check its controls in a simulated page. Actual
browser audio and phone playback have not been tested.
