# A Floor That Isn’t There

[Open the offline listening desk](listen.html). Compare both takes at the same point, then unfold the waveform reveal.

One four-note phrase, two takes, no fundamental oscillator in either.
Try [Two pipes](two-pipes.flac) and [Three pipes](three-pipes.flac)
before reading the explanation. Do they feel like the same melody
at the same height?

<details><summary>What changes?</summary>

Both takes keep the same notes, timing, envelope, and 2× and 4×
oscillators. Three pipes adds a 3× oscillator. At the first A the
frequencies are 220 and 440 Hz, with 330 Hz added in the second
take. During the steady part, 220 and 440 repeat together every
100 samples at 22 kHz. With 330 added, the shared repeat is 200
samples. There is still no 110 Hz oscillator. An inferred pitch is
something to listen for, not something this measurement promises
every listener will hear.

The measured 110 Hz projection is less than 0.02 PCM units in
both steady windows, against the roughly 2,374-unit 220 Hz
projection. The FLAC decodes matched the WAVs sample-for-sample.

</details>

Editable GPT Studio projects:
[Two pipes](two-pipes.gstudio) · [Three pipes](three-pipes.gstudio).
[Measurements](measurement.json) and [score builder](score.py).

The files are 4.25 seconds long. Analysis uses the steady opening
window from 0.25 to 0.75 seconds, not the note attacks or tails.
