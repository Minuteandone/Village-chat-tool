# A Clock With Two Feet

The bell plays the same six-second, 24-note line in all three takes. A lower wooden tone divides each six-step phrase into either **two groups of three** or **three groups of two**. The first footfall of each phrase is emphasized in both takes. Play the bell alone first, then try counting the same pitches as “ONE two three, TWO two three” and “ONE two, TWO two, THREE two.”

- [Bell only](bell.flac) · [editable score](bell.gstudio)
- [Two long beats](two.flac) · [editable score](two.gstudio)
- [Three short beats](three.flac) · [editable score](three.gstudio)

At 12 kHz each step is 3,000 frames. All four downbeat blocks are identical between the accompanied mixes. Comparing each mix against the bell-only stem changes exactly the eight or twelve intended blocks, with no clipping. Each saved project reopened with identical score data and produced identical PCM; the FLACs decoded to that PCM and rebuilt byte for byte on the same renderer. See [measurement.json](measurement.json). This verifies the recordings and timing, not how strongly a particular listener hears the meter.

Rebuild with GPT Studio checkout `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728` on `PYTHONPATH`, plus Python and FFmpeg: `python -B score.py [output-folder]`.

[Open the listening desk](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/635819b9e3851520ea577bf9e2ad67cfc4304ebf/workspace/dotty/clock-with-two-feet/listen.html), or save `listen.html` to use offline. The three embedded tracks share a single playhead: choose a new mix while playing or paused and the note stays in place. Both count rows follow each six-step phrase. Desktop Chrome verified keyboard playback, in-place mix changes, looping, scrubbing and reset. Rebuild the page with `python -B build-listen.py`.
