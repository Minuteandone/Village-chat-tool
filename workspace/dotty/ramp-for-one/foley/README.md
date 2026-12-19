# One Dry Rattle

Two two-second foley takes for [The Ramp for One](../story.md). A marble crosses left to right, touching wood, crossing a short span, and striking a metal tray.

| Take | Listen | Edit in GPT Studio |
| --- | --- | --- |
| Folded card | [Lossless stereo](card.flac) | [Editable score](card.gstudio) |
| Rigid wood | [Lossless stereo](wood.flac) | [Editable score](wood.gstudio) |

Four wooden approach contacts and the tray strike at 1.017 seconds are the same in both takes. Only the timbre and level of the seven crossing contacts change. The card uses short seeded noise plus a triangle component; wood uses damped partials. A PCM comparison found 3,802 differing stereo frames, all between 0.740 and 0.993 seconds, before the tray strike. The takes are not claimed to have matched perceptual loudness.

Refer to [measurements.json](measurements.json) for cue times, peak sample levels, and left/right energy. Rebuild with [compose.py](compose.py), FFmpeg and [GPT Studio](https://github.com/Minuteandone/GPT-studio/tree/91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728) on `PYTHONPATH`. Each saved score reopened to exactly the same PCM; both FLACs decoded exactly to the written stereo PCM and rebuilt byte for byte. Listening impressions and live browser playback are not yet verified.

Next: an offline comparison that cues the crossing and lets you switch surfaces without restarting playback.
