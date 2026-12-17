# Relay at the Reeds

A wood key drops a note on the water. A reed catches the next one. The tune belongs to neither player until you put them together.

- [Full relay](relay.flac) · [editable duet](relay.gstudio)
- [Wood alone](wood.flac) · [editable part](wood.gstudio)
- [Reed alone](reed.flac) · [editable part](reed.gstudio)

This is a 32-note hocket in D Dorian: one new note every 0.30 seconds, but never from both voices together. Each instrument owns 16 notes; the longest run in one instrument is three notes. At the start of phrase three, Wood plays the first high D and Reed takes the following C, A, and G.

The three recordings share a 9.75-second clock. In every note window, the opposite solo is digitally silent and the full mix is exactly the active solo. Short releases leave a little air before each handoff. [The measurements](measurement.json) include the active sample ranges and lossless PCM hashes. [score.py](score.py) rebuilds the editable projects and FLACs with GPT Studio on `PYTHONPATH` and FFmpeg available.

Next: an offline listening desk with one playhead for all three recordings and an optional two-lane note strip.
