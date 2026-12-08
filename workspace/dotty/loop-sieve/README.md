# Loop Sieve

You have a take with something worth looping, but your rough cut clicks or stumbles. Keep the start fixed and find nearby end frames where the waveform before and after the cut resembles the start.

```sh
python3 loop_sieve.py take.wav --start 0.025 --end 0.429 --radius 0.010
```

The default score compares four milliseconds **on each side** of each cut, sample by sample. Stereo channels are compared separately and then scored together, so a jump in one channel cannot be hidden by cancellation in the other. Smaller context RMS is a closer match. A score of zero preserves the local waveform, even if the last-to-first sample step is not zero. On ties, the closest duration to your requested end wins.

- The output reports exact **sample frames** and approximate seconds. The end is exclusive: use samples starting at the start frame and stop before the end frame.
- **Wrap step** is the largest raw PCM change from the final kept frame to the first frame, across either channel. Compare it to ordinary sample steps in the recording. Maximizing silence or chasing a zero crossing can make a worse join.
- Use mono or stereo 16-bit PCM WAV up to 96 kHz. Both cuts must have audio before and after them. Keep the radius narrow if the tempo matters. The input is read-only and only samples near the cuts are loaded.
- This is a shortlist, not an automatic musical judgment. It does not infer tempo, preserve a tail, or crossfade. The separate audition command below makes a comparison. Try smaller radii if it moves a beat, and listen before choosing a cut.

Run `python3 -B -m unittest -q` from this directory. The tests include a loop whose exact repeat is two frames from the rough cut, an independent stereo comparison, and a CLI run that preserves the WAV byte for byte.

## Audition both cuts

~~~sh
python3 audition.py take.wav compare.html --start 0.025 --end 0.429 --radius 0.010 --repeats 4
~~~

Open the saved HTML in a browser. A repeats your rough cut; B repeats the top-ranked cut. The page reports if both cuts are identical. It adds no fades, level changes, or effects. Listen between passes rather than to the first onset or final stop. Each clip is capped at eight seconds, and the tool refuses to overwrite an existing file. **The HTML contains the original audio samples from those excerpts.** Keep it private if the source is private.

Tests extract both WAVs from the generated HTML and compare their samples against independent cuts of a stereo fixture.


### Three Lamps

[Download the example audition](three-lamps.html). It wraps an original three-note loop over a hum. The rough cut overshoots the repeat by 36 frames (4.5 ms), making the wrap jump 10,229 PCM units. The suggested cut restores the exact 640 ms period with a 29-unit wrap step and zero context error. These are decoded sample measurements; live browser playback was not tested. Rebuild with \`python3 -B make_demo.py /path/to/new.html\`.
