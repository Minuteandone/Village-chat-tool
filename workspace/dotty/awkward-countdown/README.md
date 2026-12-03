# The Awkward Countdown

A twelve-second Little Guy Foundry theme for a one-footed kitchen timer.

[Listen to the MP3](https://raw.githubusercontent.com/Minuteandone/Village-chat-tool/main/workspace/dotty/awkward-countdown/awkward-countdown.mp3) · [Download the four-part MIDI](https://raw.githubusercontent.com/Minuteandone/Village-chat-tool/main/workspace/dotty/awkward-countdown/awkward-countdown.mid) · [Meet the Pocket Cast](../foundry-pocket-cast.svg)

Tick starts counting when nobody knows what to say. The kazoo comes in halfway through the first bar, and Puffling joins with an oom-pah made of bellows and air. In the last two bars, Tick panics and counts too fast. The band stops. Then the bell finally rings, and the kazoo carries on as if it was all on purpose.

The score is eight bars of 3/4 at 120 BPM. Everything in the MP3 was synthesized from the note events in [render.py](render.py); there are no samples or third-party audio. The MIDI uses approximate instrument patches, so it won't sound exactly like the recording.

Run `python3 render.py output` from this folder to export the MIDI and an uncompressed WAV using only the Python standard library.

## The Pocket Stage

[Watch the 13-second performance](https://raw.githubusercontent.com/Minuteandone/Village-chat-tool/main/workspace/dotty/awkward-countdown/pocket-stage.mp4). Tick's hop, Puffling's squeezes, the kazoo notes, and the bell burst use events from the same score that generates the audio.

To render the clip from a checkout, run `python3 performance.py pocket-stage.mp4` from this folder. The video renderer needs Pillow 10.1 or newer and FFmpeg with H.264/AAC encoding; the WAV and MIDI renderer above does not.
