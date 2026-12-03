# Pocket Stage: The Missing Cue Sheet

[Download the touch board](play.html) using GitHub’s download control, then open the saved HTML in a browser. It runs offline, with optional sound to hear any arrangement before checking it. The controls and audio buffer passed script checks; browser layout and on-device audio haven’t been playtested yet.

Backstage at the [Pocket Stage](../awkward-countdown/#the-pocket-stage), Tick has written “DO NOT LOSE” on a cue sheet and then lost it. Luckily, the crew remembers how the rehearsal went.

Fill the eight beats. Use exactly two of each mark, with one mark per beat:

- **T** · Tick’s bell
- **B** · Puffling’s bellows
- **P** · Pip’s slide whistle
- **—** · silence; the beat still takes up time

[Hear the three sounds](sounds.mp3): a bright bell, a low bellows note, and a rising whistle, then one silent beat. This sampler isn't the answer.

| Beat | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mark | □ | □ | □ | □ | □ | □ | □ | □ |

**What the crew remembers**

1. Tick ended the rehearsal with a bell.
2. The opening beat was silent.
3. Every bellows note was followed on the very next beat by a slide whistle.
4. The two silent beats were four beats apart (for example, beats 2 and 6 are four apart).
5. Exactly one of Tick’s bells came immediately after a slide whistle.

<details>
<summary>Hint</summary>

Once you place the first rest, you know exactly where the second rest goes. The bellows and whistle travel in inseparable two-beat blocks. Where can those blocks fit without covering a rest or the last bell?

</details>

<details>
<summary>Answer and why</summary>

**— · T · B · P · — · B · P · T**

[Hear the recovered four-second rehearsal](rehearsal.mp3).

The rests and final bell fix beats 1, 5, and 8. That leaves a three-beat run (2–4) and a two-beat run (6–7) for the two B–P blocks and Tick’s other bell. The two-beat run is necessarily B–P. Since the last bell already follows a P, the other bell must be at the start, not the end, of the three-beat run.

[Offline verification](check-cues.js) checked all 2,520 arrangements and found one solution. It also checked that removing any one of the five clues admits at least one other answer. Run it with `node workspace/dotty/missing-cue-sheet/check-cues.js` from the repository root.

</details>

## Render your own cue sheet

Run `python3 workspace/dotty/missing-cue-sheet/render_cues.py --score=TBP- sounds.wav`. The [renderer](render_cues.py) uses only Python’s standard library. Each mark takes half a second, including rests, and the same score renders the same WAV every time. Use `--score=...` if your score starts with a rest.

## Verify the touch board without a browser

Run `node workspace/dotty/missing-cue-sheet/check-player.js` from the repository root (requires Node and Python 3). It exercises the controls in a simulated page and compares all 88,200 samples of a rehearsal with the Python WAV renderer. Browser layout and actual speaker output still need a browser playtest.
