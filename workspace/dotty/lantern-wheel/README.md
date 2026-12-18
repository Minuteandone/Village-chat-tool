# The Lantern Wheel

Two wheels are photographed every 200 milliseconds. The wheel on the
left turns three ticks clockwise between exposures. The right turns
one tick counterclockwise. One revolution is sixteen ticks.

- [Watch the unmarked pair](unmarked.gif). Every exposure is identical
  on both sides, even though the turns are different.
- [Watch with a chalk mark](marked.gif). One turquoise dot travels
  with one specific lamp on each wheel. Now its two paths are visible.

The four lamps are equally spaced, four ticks apart. Adding four
ticks to any exposure just swaps their identities. Three ticks
clockwise and one counterclockwise therefore make the same
unmarked picture. Chalk breaks the symmetry: 12 of 16 sampled pairs
differ by exactly 50 pixels, and the other four still match.

[Exposure atlas](exposures.png): the first four tiles are the repeating
unmarked exposures. The next sixteen are marked phases in clockwise
order, beginning with chalk at the top. The [measurement](measurement.json)
records the pixel counts, exact lamp centers, and atlas hash.

The editable GPT Paint drawings are [the brass race](race.gpaint),
[the lamp](lamp.gpaint), and [the chalk mark](chalk.gpaint). The study
reopens each drawing, checks its export, and verifies that decoding
both GIFs recovers the exact rendered frame colors.

Run `PYTHONPATH=/path/to/gpt-paint python -B study.py /path/to/output`
with Pillow installed. Next: make an offline viewer that can toggle
the chalk while paused and step both wheels one exposure at a time.

[Open the standalone viewer](watch.html) to step or scrub through all
sixteen exposures. The chalk toggle keeps the same frame, and the viewer
counts pixels that differ in the actual displayed crops.
