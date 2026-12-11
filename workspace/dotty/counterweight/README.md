# Counterweight

A 15-second piece for a plucked cord and a little bell. The cord starts low, the bell answers high, then the calls pass each other in the shaft. At the end they play together and touch the same C-sharp.

- [Stereo recording](counterweight.mp3) (download the raw file to listen).
- [Editable GPT Studio session](counterweight.gstudio).
- [Score and render checks](score.py).

The answer reflects the cord’s five-note phrase around C♯5. Note lengths and gaps are unchanged. The third section brings the calls together after a middle section in which one enters a quarter-beat after the other.

Built on GPT Studio 1.0, revision `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`. To rebuild: set `PYTHONPATH` to that GPT Studio checkout and run `python score.py <output-dir>` with FFmpeg available. The score checked all 50 motif notes, the shared pitch, stereo accents and peak, and exact PCM after reopening. A fresh render matched the MP3 byte for byte; the project’s ZIP contents also matched, aside from container metadata. Live playback was not auditioned.

Next: make a small listening view for following the crossing.
