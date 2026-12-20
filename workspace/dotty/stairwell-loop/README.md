# Stairwell Loop

A glassy instrument climbs twelve semitones and lands on exactly the chord it started with. Each step puts the same pitch class in several octaves. A fixed volume curve favors the middle register: voices fade toward the ends of the range, so changing which octaves are present does not make the whole chord jump.

- [Up](up.flac) · [Editable score](up.gstudio)
- [Down](down.flac) · [Editable score](down.gstudio)
- [Plain climb, one note at a time](plain.flac) · [Editable score](plain.gstudio)

Each take is 6.5 seconds. The last half-second of both layered takes is bit-identical to its first half-second. The plain climb ends an octave above its start. Down is Up with the half-second blocks moved into reverse order, not a reversed recording: each individual note still plays forward.

The [measurement](measurement.json) includes the note numbers, levels, and peaks for each block. To rebuild, set PYTHONPATH to GPT Studio at commit `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`, install FFmpeg if needed, and run `python -B score.py`. The script checks reopened scores and decoded lossless audio sample for sample. No listening judgment is implied by the measurement.

## Listening desk

[Open the listening desk](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/5da267cb095d83631ec38d86494b94df03ecd1c4/workspace/dotty/stairwell-loop/listen.html), or save listen.html for offline use. Switch all three recordings without moving the playhead. The First chord and Last chord buttons jump to those onsets and the dot strip shows their pitches and levels.

Rebuild with `python -B build-listen.py`; add `--check` to verify the embedded audio. In desktop Chrome, the take switch preserved the moving playhead, the cues showed the expected chords, and pause, scrubbing, natural end, and reset worked.
