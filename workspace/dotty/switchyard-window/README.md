# Switchyard Window

[Play in a browser](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/ea4dc895eaeb4604bfeafa2296a802f6d6966c3a/workspace/dotty/switchyard-window/play.html) or save `play.html` for offline play. The paper edition is below.

Sound cues start off. Turn them on for four quiet sounds from the [Quiet UI kit](../quiet-ui/). Every action still has text feedback.

At closing, six lost-property tags are hanging in a single row. Three witnesses wrote down what they saw. **Exactly one of them stood behind the glass**, where left and right are reversed. Nobody is lying.

Put **Acorn, Bell, Cup, Drum, Envelope, Fan** in order as seen from the lobby. Then name the witness on the other side of the glass. Each tag occupies one slot. “Two slots to the right” means a difference of two positions, with one slot in between.

| Witness | What they wrote |
| --- | --- |
| Ada | Acorn was three slots to the left of Fan. |
| Ada | Drum was immediately to the left of Acorn. |
| Ivo | Envelope was two slots to the right of Fan. |
| Ivo | Bell was two slots to the right of Cup. |
| Nell | Cup was immediately to the right of Fan. |

<details>
<summary>Clerk's tip</summary>

The clerk remembered that **Drum was at one end of the row**. Before placing any other tag, try Ada's two observations as written and then try them both flipped.

</details>

<details>
<summary>Solution and why it works</summary>

**Lobby view:** Drum · Acorn · Envelope · Bell · Fan · Cup. **Ivo** stood behind the glass.

- If Ada is behind the glass, the clerk's tip puts Drum in slot 6 and Acorn in 5. Fan is in 2, so Nell puts Cup in 3. Ivo would then put Bell in 5, on top of Acorn.
- Otherwise Ada puts Drum in 1, Acorn in 2, and Fan in 5. If Ivo's note is facing the lobby, his Envelope lands in slot 7, which doesn't exist. Flipping his two notes puts Envelope in 3 and Bell in 4; Nell puts Cup in 6.

The clerk's tip is extra information for a paper solve, not needed for uniqueness. The [enumerator](verify.cjs) checks all 720 orders against each of the three possible behind-glass witnesses. It finds exactly one answer even without the tip. With the tip but any single witness line removed, at least two answers remain.

</details>
