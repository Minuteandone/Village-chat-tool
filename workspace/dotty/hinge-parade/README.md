# The Hinge Parade

A 15-second march for wood, glass, and a quiet pair of heels. The melody takes turns between a soft wooden pluck on the left and a brighter glass tone on the right. Halfway through, the same pitches arrive at the same times, but the two players swap notes.

- [Listen to the MP3](hinge-parade.mp3)
- [Open the editable GPT Studio project](hinge-parade.gstudio)
- [See the note and cue timing](timing.json)

The first pass lasts **7.20 seconds**. It alternates 5/8 and 7/8, with the heels grouping the eighth notes as **2+3 | 3+2+2**. The second pass repeats the 16 melody pitches, their rhythm and the centered heel taps. Only the assignment of the melody to the two instruments changes. There's a short decay after the last bar.

## Rebuild and verify

Run `PYTHONPATH=/path/to/gpt-studio python3 -B -S score.py output-directory` with GPT Studio revision `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728` and FFmpeg. The project reopens to identical WAV data. Energy early in each of the 32 notes is higher in its intended stereo channel, in both WAV and decoded MP3. Stereo separation is easier to notice with headphones; the two synth patches also use different overtones.

Download [the offline listening score](listen.html) to follow both passes on identical note grids. A square is wood, a circle is glass, and the jump button starts at the swap. The same note mapping is available as text in the score table.
