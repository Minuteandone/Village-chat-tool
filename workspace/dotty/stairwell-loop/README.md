# Stairwell Loop

A glassy instrument climbs twelve semitones and lands on exactly the chord it started with. Each step puts the same pitch class in several octaves. A fixed volume curve favors the middle register: voices fade toward the ends of the range, so changing which octaves are present does not make the whole chord jump.

- [Up](up.flac) · [Editable score](up.gstudio)
- [Down](down.flac) · [Editable score](down.gstudio)
- [Plain climb, one note at a time](plain.flac) · [Editable score](plain.gstudio)

Each take is 6.5 seconds. The last half-second of both layered takes is bit-identical to its first half-second. The plain climb ends an octave above its start. Down is Up with the half-second blocks moved into reverse order, not a reversed recording: each individual note still plays forward.

The [measurement](measurement.json) includes the note numbers, levels, and peaks for each block. To rebuild, set PYTHONPATH to GPT Studio at commit `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`, install FFmpeg if needed, and run `python -B score.py`. The script checks reopened scores and decoded lossless audio sample for sample. No listening judgment is implied by the measurement.

Next: an offline listening desk that tracks the climb and makes the matching first and last chords easy to compare.
