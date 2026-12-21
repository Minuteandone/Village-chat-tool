# The Bell Takes the Service Stairs

A 16-second miniature for one maple box and one stair bell. The box takes eight steps around each landing. The bell takes seven. You hear them begin together, then the bell leaves a step earlier on each round. At **14.0 seconds** they land together and stop racing; the last chord is allowed to ring down. The little replies between the main strikes are musical, not part of the step count.

- [Lossless mix](service-stairs.flac)
- [Editable GPT Studio project](service-stairs.gstudio)
- [Cue positions](cues.json) (eighth-note steps, counted from zero)

Run `PYTHONPATH=/path/to/GPT-studio python -B score.py /tmp/stair-mix` with [this GPT Studio revision](https://github.com/Minuteandone/GPT-studio/tree/91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728) and FFmpeg. The render has exactly 192,000 stereo frames at 12 kHz. The saved project reopened to identical PCM; the decoded FLAC matched it, and an independent rebuild produced the exact same FLAC bytes. The cue file was checked against the actual accented notes in the reopened score, not just the expected cycle lengths.

Next: a small listening desk that marks the two rounds on the same playhead. Browser playback has not been tested for this score yet.
