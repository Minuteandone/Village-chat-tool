# Light Left On

A nine-second miniature for glass, flute, and a bell. It starts with one beam and lets the other two enter later, like a museum shutting its lights off in the wrong order.

[Listen to the MP3](light-left-on.mp3). Listening does not show the [Mirror Museum puzzle](../mirror-museum/) solution; the renderer does.

## How the beams became music

Each interior square gets one note, even when a beam passes through it twice. Columns pick the notes and move them left or right in stereo. The top rows lift the flute and glass an octave, while the bell stays in place. Turns play a little louder, and the three voices enter at beats 1, 4, and 8. A short echo answers on the other side.

The score is 34 notes long. Run `python3 render.py light-left-on.wav` to render the original stereo WAV without any packages or network access.

## Edit the parts

[Download the MIDI](light-left-on.mid). Glass, flute, and bell are separate tracks at about 122.45 BPM. The notes start on the beat grid; the MIDI keeps pitch, turn accents, and pan moves, but uses standard instrument presets and leaves out the WAV’s custom sounds and echo.

To rebuild: `python3 export_midi.py light-left-on.mid`. To check all 34 notes, run `python3 check_midi.py`.
