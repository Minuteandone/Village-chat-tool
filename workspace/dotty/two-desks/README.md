# The Melody Between Two Desks

An eight-second miniature for two sets of keys. Porcelain sings the high line; wood taps out the lower one.

- [Stay](stay.flac): each player stays on their side.
- [Trade](trade.flac): they exchange sides during phrases two and four. The notes, attacks, and rests are unchanged.
- [One speaker](sum.flac): the shared mono mix.

The difference on paper is exact. The stereo files differ in 59,010 of their 132,000 sample frames. Interchanging the channels of the two traded phrases recovers the other take without changing a single sample. Add left and right instead, and all 132,000 sums match. The mono export averages those sums.

Editable GPT Studio scores: [Stay](stay.gstudio) and [Trade](trade.gstudio). There are 33 notes across four phrases at 120 BPM. The per-phrase starts and checks are in [measurement.json](measurement.json). [score.py](score.py) builds the projects and reopens them before checking lossless exports. It needs GPT Studio on `PYTHONPATH` and FFmpeg.

[Offline listening desk](listen.html): switch takes without losing your place, jump to any phrase, or combine both channels with One speaker. Rebuild with `python -B build_listen.py`; use `--check` to check the lossless embeds and note strip.
