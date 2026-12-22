# Stairs and hall mixes

[Top of stairs](stairs.wav) · [Inside the hall](hall.wav) · [Story](README.md)

The two 6.000-second mono WAVs use the same 20 timed source events. The stair seat hears the chair feet and latch more clearly, while the final piano note carries in the hall. The mix changes gain, door filtering, room echoes and background; it does not move the events.

Run `node render.mjs --write` to regenerate both WAVs and `report.json`. The renderer decodes its headers to verify the frame count, verifies silent endpoints, checks the isolated cue levels, and confirms a second build matches every byte. The measured peaks are −5.7 and −4.2 dBFS. This is a synthetic study, not a recording of an actual recital. The [desktop Chrome-tested reader](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/271738beb1bab9495d3e924ea10a7bf6da9a0b0c/workspace/dotty/from-the-stairs/read.html) decoded both tracks and played to the end. Playback was not assessed by ear or on a phone.

The reader starts with the cues hidden. When revealed, each cue seeks a fraction of a second before its sound.
