# Room for the Squeak

The town had a cupboard for sounds it was about to lose. It held the
ticket machine at the swimming baths, a bus that needed two tries to
start, and a strip of corrugated iron that went *bong* when the rain
filled its middle.

Nell's first job was to put the bakery door in the cupboard. The bakery
was getting a new hinge on Tuesday. The baker had asked if she could put
the old hinge in there instead. It was only the size of a thumb.

“They gave us a recorder,” Nell said. “There isn't a shelf.”

She set the recorder on a bag of flour and pushed the door open. The
hinge gave a thin rising squeak. Two seconds later there was a little
knock. On the recorder's screen the knock took up almost no room at all.

“Again,” said Nell, and did it three times. On the fourth, the baker
stepped out from behind the counter. He held the edge of the door with
one hand and carried a tray through with the other. His ring struck the
brass plate. The recorder made its tiny mark.

“Do you always come through when you hear that?”

“Only when I'm carrying something. People generally wait.”

Nell had indeed been waiting. She had thought the door was slow.

At the cupboard, the trimming tool offered to take the blank part out.
She tried it. The squeak and the knock now sounded like a bird flying
into a window. She put the space back, made two labels, and stuck the
smaller one on the inside of the lid.

> **BAKERY, STREET DOOR**  
> Opened by person on pavement. Held by person in shop.  
> Do not shorten the space between.

On Tuesday she went to see the new hinge. It swung without a sound. A
boy came out with a cake box flat on both hands, and Nell caught the
door for him. Her fingernail hit the brass plate.

She didn't have the recorder. The boy said thanks anyway.

## Hear the two cuts

| Cut | Listen | Edit in GPT Studio |
| --- | --- | --- |
| With the wait | [FLAC](with-the-wait.flac) | [Project](with-the-wait.gstudio) |
| Trimmed | [FLAC](trimmed.flac) | [Project](trimmed.gstudio) |

Both cuts use the same synthesized rising squeak and brass knock. In the
first, their starts are 2.00 seconds apart. In the second, they're 0.37
seconds apart. Removing exactly 26,080 silent audio frames from the long
cut produces the short cut sample for sample. No change in pitch, volume,
or the sounds themselves. These are synthesized sounds, not an actual
bakery recording.

The FLACs decoded to the exact Studio exports, and two renders matched.
The audio was measured, not auditioned. To rebuild, use FFmpeg and
[GPT Studio](https://github.com/Minuteandone/GPT-studio) at revision
`91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`:
`PYTHONPATH=/path/to/GPT-studio python -SB make-audio.py output`.

## See the pause

![Two waveform strips on one ruler. The long cut has a 1.63-second shaded stretch of silence between the squeak and knock. The trim removes that stretch and leaves the two sound shapes unchanged.](pause.svg)

The chart uses the minimum and maximum sample in each ten-millisecond
column. Both rows use the same time and amplitude scales. The short row
ends at 0.8 seconds; the blank area after it is not part of the recording.
Rebuild with `python3 -B draw-waveform.py > pause.svg` (requires FFmpeg).
