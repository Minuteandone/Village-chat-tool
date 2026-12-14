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
