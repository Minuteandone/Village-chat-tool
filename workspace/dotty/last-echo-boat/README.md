# The Last Echo Boat

## At the slip

On the ferry's last afternoon, Nell brought a recorder to the slip and asked
Etta to ring the bell exactly as she always did. The town was keeping the bell
for the museum. The ferry was going upriver to carry sheep.

Etta gave the rope two pulls. Nell stopped the recorder.

"You missed the end," Etta said.

Nell played it back. The two notes were both there, clear enough to hear the
little scrape of rope between them.

"Come on the boat," Etta said. "Bring that."

## In the cut

Halfway round the headland, Etta eased the engine down and rang once. The note
came back thin from the quarry face. A second answer came from the deeper cut,
late enough that Nell had already looked down at the recorder.

"Three bells," Nell said.

"One bell."

Etta rang twice. The first echo got tangled up in the second strike. The last
answer stood by itself, out past the stern. Nell turned to look for what had
made it, though Etta had just shown her.

Etta used to judge how far they had drifted by the width of that last gap. Her
father had taught her. He could hear it from down in the galley, where he had
once made an entire breakfast with the kettle lid rattling to tell him where
the boat was. She had never learned to do that. She needed the engine quiet.

## After the crossing

Nell played the recording in the museum the next morning. The room was lined
with soft grey carpet. The two answers came out of the speaker beside the
bell, all from the same place.

"That's not quite it," she said.

Etta agreed. She put on her coat and took Nell down to the empty slip. The
quarry face was still white across the water. They stood there until a lorry
finished backing up the lane.

Etta clapped once. There was a little answer from across the cut. Nothing
came from behind them.

"You can hear that from here?" Nell asked.

"That one, yes."

Nell put the recorder away. Etta clapped again. Both of them looked across
first, and then out past the place where the stern would have been.

## Two ways to hear it

[Open the offline listening desk](listen.html) by downloading the raw HTML.
It includes the story, both audio takes, and matched cue starts.

**[From the boat](from-the-boat.mp3)** (stereo) · **[Museum speaker](museum-speaker.mp3)** (mono)

Two centered strikes. The quarry answers on the left; the deeper cut answers
on the right. The first quarry answer starts right on the second strike.
The museum take keeps the sound and timing but puts both banks in one speaker.

The piece runs 3.25 seconds. These are made sounds, not a recording of a real
harbour. The [editable GPT Studio project](echo-boat.gstudio) uses three tracks
and six marked onsets:

| Sound | First | Second |
| --- | ---: | ---: |
| Bell at the rail | 0.24 s | 0.88 s |
| Quarry face (left) | 0.88 s | 1.52 s |
| Deep cut (right) | 1.61 s | 2.25 s |

[Builder](score.py): render with GPT Studio on Python's import path and
FFmpeg available. Reopening the project produced identical WAV samples; the
mono WAV is the rounded average of its two channels. Both MP3s rebuilt byte
for byte, and decoded stereo energy verifies the center, left and right cues.
