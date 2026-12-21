# Leave the Hiss In

A short story from the cinema in [The Last Film Can](../last-film-can/). No sound is needed to read it. [Open the listening edition](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/249a9ff354bfee16f7fa5c2da1a9d433f6bcc758/workspace/dotty/leave-the-hiss/read.html) or download [the standalone HTML](read.html).

On their last night at the Rialto, Wren set a recorder on Seat K12 and asked everybody to leave the auditorium for one minute. They wanted a clean recording of the room. “Nothing in it,” they told the usher. “Just how it sounds.”

From the lobby came eleven short clicks. The usher had forgotten about the exit sign: after closing, he switched off its little row of bulbs one at a time. The middle one had been dead for years. He always pushed that switch anyway.

Wren tried again. This time a penny rolled under a seat and came to rest against the recorder stand. They found it afterward and put it on the arm of K12, in case its owner came back.

The third take was only hiss. Wren listened right to the end before noticing what was wrong: the fan was gone. While they had been underneath the seats, the usher had finally turned it off. There was no one left to cool.

In the edit, they could have used the third take. All they needed was something to sit between “Mind the step” and the end credits. Instead Wren cut in the first. In the middle of the little row of clicks, there was a space for the dead bulb. They could almost see his finger pressing it.

At the bottom of the caption sheet, where the old template said **[silence]**, Wren typed **[the usher turns off the sign]**. Then they went back for the penny.

---

## Listen to the two takes

- [Leave the gap](keep-gap.flac): position seven is silent. The sixth and seventh audible clicks are 640 ms apart.
- [Close the gap](close-gap.flac): every click is 320 ms from the next. The 320 ms saved in the middle goes at the tail.

Both takes are 5.25 seconds long and use the same 11 switch recordings and fan bed. The first six click onsets align. Download the FLACs to play locally. Nothing autoplays.

Run `python -B render.py --check` with FFmpeg installed to reproduce the exports. The render compares both lossless decodes against their original PCM and verifies each click independently by subtracting the identical fan bed. See the [cue report](cue-report.json) for exact sample positions.

Run `python -B build_reader.py --check` to verify the single-file reader. It embeds the original FLACs and derives both cue strips from the verified sample positions. Desktop Chrome verified playback and rewind.
