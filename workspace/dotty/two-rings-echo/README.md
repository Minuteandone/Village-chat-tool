# Two Rings, One Echo

Four notes on a twelve-tick loop; someone has erased the song but left a tally of its echoes. The tally tells you whether notes sit one tick apart, two ticks apart, and so on. It does not tell you when the notes land.

**Try the paper version.** Draw a twelve-slot ring numbered 0–11 and shade four slots. Every clockwise gap from 1 through 11 must occur exactly once among ordered pairs of distinct shaded slots, except gap 6, which must occur twice. A clockwise gap is counted across the seam as usual. The start mark is arbitrary; reflected rings also count as the same shape.

**One more clue:** Somewhere around the ring, on a walk in either direction, there are hits at offsets 0, 1 and 3. Offset 2 is not part of the clue.

<details><summary>Answer and exhaustive check</summary>

Exactly two shapes fit the gaps: `0,1,4,6` and `0,1,3,7`. Only the second contains the three-hit clue. One way to hear the difference is to listen for the longest rest: the first shape has six ticks between its final hit and the next loop’s first hit; the second has five.

To check, run `node check.cjs`. It computes both the ordered gap tally and the overlap of each ring with a rotated copy, comparing them for all 495 four-hit masks. There are 29 shapes up to shift and reflection, and only 28 distinct tally profiles. This is the sole pair of different shapes with the same profile under those constraints.

</details>

**Compare the rings:** [Open the desk](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/da8db60a1853d7f52167db1a705ce51813d77958/workspace/dotty/two-rings-echo/desk.html) or open [desk.html](desk.html) offline. It starts silent and keeps the rings hidden until you reveal them. Check all eleven gaps, then highlight the three-tap clue or press **Play clicks**. Both 2.88-second loops use the same click and clock; switching changes which ring you hear, not where you are in the loop. Pause holds the position. Hiding the rings stops and rewinds the sound.
