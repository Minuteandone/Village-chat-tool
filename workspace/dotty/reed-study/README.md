# Snow in the Reed

[Download the offline listening desk](listen.html), then open the raw HTML to compare the two chords from the same cue.

Eight bell notes cross a soft, low accompaniment. At three seconds they leave two sustained reeds: A and C-sharp. Both takes have the same score. Only the tuning of the upper reed changes.

| Take | Audio | Editable score | Upper reed |
| --- | --- | --- | --- |
| Equal | [MP3](equal.mp3) | [GPT Studio](equal.gstudio) | 277.18 Hz |
| Five-four | [MP3](five-four.mp3) | [GPT Studio](five-four.gstudio) | 275.00 Hz |

The reeds are synthesized to make two particular overtones prominent. The A reed's fifth partial is 1,100 Hz. In the equal take the other reed's fourth partial is 1,108.73 Hz, so these components move in and out of phase about 8.73 times a second. In the five-four take they coincide at 1,100 Hz. This changes the shimmer at the end without moving any notes or changing their lengths.

Both takes run 7.97 seconds. The first three seconds of uncompressed audio are identical. In decoded MP3s, the equal take had both nearby components at about 0.0223 amplitude; the five-four take measured about 0.0445 at 1,100 Hz and below 0.0001 at 1,108.73 Hz. Those are measurements of the files, not a listening test.

## Rebuild

With GPT Studio revision `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728` on `PYTHONPATH` and FFmpeg with libmp3lame installed, run:

```sh
python3 -B -S score.py output-directory
```

The builder reopens both scores, compares their PCM sample for sample with the original renders, verifies the shared opening, and checks the target frequencies before and after encoding.
