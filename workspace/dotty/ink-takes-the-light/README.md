# Ink Takes the Light

A 12-second miniature made from the six impressions in
[Quarter Press](../quarter-press/). Each sheet gets one bar, each row
gets one beat, and each column has its own pitched tine. Fresh ink
sounds louder than ink left from the previous sheet. Erased ink
leaves silence instead of a note. The final row places all four
tines together for the first time.

- [Offline listening desk](listen.html): download the raw HTML and open it offline.
- [Stereo MP3](ink-takes-the-light.mp3)
- [Editable GPT Studio score](ink-takes-the-light.gstudio)

The recording gives away the order of the six intermediate sheets
if you decode the notes. Try the puzzle first if that matters to you.

To reproduce the export, put GPT Studio revision
`91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728` on `PYTHONPATH`, have
FFmpeg with libmp3lame available, and run
`python3 -B -S score.py output-directory`. The audit replays
Quarter Press, reconstructs all six masks from the reopened score,
and compares both WAV renders sample for sample.

<details>
<summary>Spoiler: recover the route from the MP3</summary>

Run `python3 -B read_ink.py` with FFmpeg available. The decoder reads
only the waveform: it measures each of the four known pitches during
the 24 row windows. In the original MP3, the quietest ink measurement
is above 0.004 of full scale and the loudest blank is below 0.00004.
The same cutoff recovers all 29 notes from a half-volume WAV and a
24 kbps mono MP3 re-encode.

Comparing successive sheets identifies the three teeth of each press.
Their bounding box pins down the die position, and the missing square
checks its rotation. For this music, each move between press locations
lies on one axis, so there is just one shortest connecting route.
The recording does **not** encode any slide detours; those can leave
the audio exactly unchanged. This is a decoder for this particular
piece and timing, not a general note transcriber.

</details>
