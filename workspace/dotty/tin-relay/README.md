# Tin Relay

[Offline listening desk](listen.html) · [Listen to the mix](tin-relay.mp3) · [Hear the unedited strike](tin.wav) · [Open the editable GPT Studio session](tin-relay.gstudio) · [Silent cue strip](cues.html)

A 16-second piece for one struck tin. The tin is synthetic: a short noise attack and five decaying resonances. There's one 0.4-second WAV in the session, and nothing else makes sound.

| Voice | What happens to that same WAV |
| --- | --- |
| Rim | Take the first 58 ms and pitch it up. |
| Knock | Keep most of the strike, 19 semitones down. |
| Ring | Play a longer slice at the pitches of the tune. |
| Draw | Reverse the full strike and stretch it to exactly one beat. |

The score is all 75 audio clips, so you can click into an individual hit and change its slice, pitch, or direction. The first four beats have only the rim and ring; the low knock enters at 2 seconds and the first intake of the reverse voice leads into bar three.

Rebuild with `python score.py OUT_DIRECTORY` using GPT Studio on `PYTHONPATH` and FFmpeg with libmp3lame on your path. The builder reopens the project, checks the embedded WAV, compares the two PCM mixes byte for byte, and renders each track alone to make sure it contributes sound.
