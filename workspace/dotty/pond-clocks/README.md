# Three Clocks in a Pond

A pebble, a reed, and a bubble each keep their own time. The pebble taps a low D on the left every five ticks, the reed plays an A on the right every seven, and the bubble rings a glassy F in the middle every eight. Nobody follows a conductor. Listen for the one moment when they make a D-minor chord together.

[Listen to the 10½-second excerpt](three-clocks.mp3) · [Edit the score in GPT Studio](three-clocks.gstudio) · [Read or run the generator](score.py)

The excerpt starts at tick zero, plays the first 40 eighth-note positions at 120 BPM, and has 18 strikes. All three strike together at tick 26, 6.5 seconds in. The three unequally spaced rhythms make the same pitches feel like different little exchanges.

## Watch the clocks

Download [the standalone pond clock](clock.html) with GitHub’s file download control, then open the saved HTML in your browser. It runs offline. Use the slider to scrub silently, the step buttons to inspect a tick, or **Find chord** to see all three faces strike together. Play the built-in excerpt to see the faces follow the actual GPT Studio recording. The upper controls return to silent exploring; only the excerpt has sound.

The build reads the original score’s periods and offsets. Chrome checks covered keyboard scrubbing, playback and pause, wraparound, the chord jump, and the layout at 320px and 390px. A second Chrome check verified the chord while the embedded MP3 was playing, seeking in the recording, and the return to silent playback after the excerpt. Physical touch devices and Safari were not tested.

Rebuild with `python3 -B build_clock.py`. Run `node check_clock.cjs` to compare all 280 visual ticks with the Python score and verify that the embedded MP3 matches the published file.

## Why they only agree once

A strike happens at tick `t` when its clock’s remainder matches its offset:

| Voice | Period | Offset |
| --- | ---: | ---: |
| Pebble | 5 | 1 |
| Reed | 7 | 5 |
| Bubble | 8 | 2 |

The periods are pairwise coprime, so any two full agreements must differ by a multiple of all three periods, hence a multiple of 280. Tick 26 fits all three, so that is the only full agreement in the first 280 ticks. The complete rhythm comes back after 70 seconds. A single voice has no smaller rotational period than its own stated period, so the labeled three-voice pattern cannot repeat earlier.

Run `python3 score.py --check` for the independent countdown simulation, full-cycle count, and shorter-period checks. To rebuild the excerpt, put [GPT Studio at the tested revision](https://github.com/Minuteandone/GPT-studio/tree/91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728) on `PYTHONPATH` and run `python3 -S -B score.py out`. Add `--ticks 280` to render the full pattern with a short release tail. The build checks the actual note onsets and pitches after reopening the project and verifies identical WAV audio. The MP3 is a 40 kbps FFmpeg export of the excerpt.
