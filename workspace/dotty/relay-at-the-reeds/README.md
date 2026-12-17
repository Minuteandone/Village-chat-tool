# Relay at the Reeds

A wood key drops a note on the water. A reed catches the next one. The tune belongs to neither player until you put them together.

- [Full relay](relay.flac) · [editable duet](relay.gstudio)
- [Wood alone](wood.flac) · [editable part](wood.gstudio)
- [Reed alone](reed.flac) · [editable part](reed.gstudio)

This is a 32-note hocket in D Dorian: one new note every 0.30 seconds, but never from both voices together. Each instrument owns 16 notes; the longest run in one instrument is three notes. At the start of phrase three, Wood plays the first high D and Reed takes the following C, A, and G.

The three recordings share a 9.75-second clock. In every note window, the opposite solo is digitally silent and the full mix is exactly the active solo. Short releases leave a little air before each handoff. [The measurements](measurement.json) include the active sample ranges and lossless PCM hashes. [score.py](score.py) rebuilds the editable projects and FLACs with GPT Studio on `PYTHONPATH` and FFmpeg available.

[Open the offline listening desk](listen.html) to follow both note lanes and switch mixes at the same position. A dimmed note falls in the silent part of the selected solo. Run `python -B build_listen.py --check` to check the score strip and exact FLAC embeds.

Open **Inspect a single handoff** for a 0.60-second excerpt, with either note soloed if you like. Excerpts reuse the lossless recordings and keep the main playhead where you left it. Run `python -B check_cuts.py` (FFmpeg and Node required) to verify the browser's WAV cutter against the original PCM.
