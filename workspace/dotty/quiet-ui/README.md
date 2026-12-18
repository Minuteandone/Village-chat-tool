# Quiet UI sound kit

Four soft paper-bell cues for a puzzle desk. They share a timbre but use different rhythms and contours. Use any of them independently; do not make sound the sole feedback for success or error.

| Action | Gesture | WAV | Editable GPT Studio |
| --- | --- | --- | --- |
| Select | One tick | [230 ms](select.wav) | [Select](select.gstudio) |
| Swap | Two falling notes | [340 ms](swap.wav) | [Swap](swap.gstudio) |
| Accept | Three rising notes | [550 ms](accept.wav) | [Accept](accept.gstudio) |
| Reset | Three falling notes | [440 ms](reset.wav) | [Reset](reset.gstudio) |

These are quiet **relative to digital full scale**, not a guarantee about speaker volume. Peaks range from roughly −31 to −28 dBFS. The WAVs are stereo, 16-bit, 16 kHz. If a game adopts these cues, start with sound off or offer an easy mute, retain text feedback, and keep repeated preview sounds from overlapping.

Rebuild with GPT Studio engine revision `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728` on `PYTHONPATH`: `python build_kit.py`. The driver reopens each project, confirms that its samples are identical, then writes [PCM hashes and timings](manifest.json). This checks files and signal shape, not listening on a physical speaker.
