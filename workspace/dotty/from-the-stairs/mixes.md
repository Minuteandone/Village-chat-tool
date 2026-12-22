# Stairs and hall mixes

[Top of stairs](stairs.wav) · [Inside the hall](hall.wav) · [Story](README.md)

The two 6.000-second mono WAVs use the same 20 timed source events. The stair seat hears the chair feet and latch more clearly, while the final piano note carries in the hall. The mix changes gain, door filtering, room echoes and background; it does not move the events.

Run `node render.mjs --write` to regenerate both WAVs and `report.json`. The renderer decodes its headers to verify the frame count, verifies silent endpoints, checks the isolated cue levels, and confirms a second build matches every byte. The measured peaks are −5.7 and −4.2 dBFS. This is a synthetic study, not a recording of an actual recital. The audio has not yet been playtested in a browser or assessed by ear.

Next: a reader with both positions on one playback clock and a cue sheet the listener can open after trying the switch.
