# The Bass That Isn't There

Three two-second, level-matched tones. Compare the first with the reference: does it sound like a version of the same low note?

| Lossless sample | Tones in the recording | Steady waveform repeats at |
| --- | --- | --- |
| [Missing bass](missing.flac) | 330, 440, 550 Hz | 110 times a second |
| [Reference](reference.flac) | 110 Hz | 110 times a second |
| [Higher repeat](higher.flac) | 440, 660, 880 Hz | 220 times a second |

The first sample has no 110 Hz oscillator. Its three components nonetheless all return to their starting phase after 1/110 second. A listener may hear that repetition rate as a pitch even without a tone at that frequency; this is called the missing fundamental. See the [McDermott and Oxenham pitch review](https://mcdermottlab.mit.edu/papers/McDermott_Oxenham_2008_pitch_music_CONB_review.pdf). The repeat measurements here describe the signal, not what any listener heard.

The three editable .gstudio scores were rendered with GPT Studio at `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`. Run `PYTHONPATH=/path/to/GPT-studio python score.py` with ffmpeg available. Reopened scores and decoded FLAC exactly matched the original PCM. The measured steady portion repeated exactly every 200 samples for the first two sounds and 100 for the third. The steady RMS matched within 1%; equal RMS is not a promise of equal perceived loudness. Starts and tails are faded and are not part of the repeat test.

Next: a listening desk that lets you switch takes without starting over and reveal the answer after listening.
