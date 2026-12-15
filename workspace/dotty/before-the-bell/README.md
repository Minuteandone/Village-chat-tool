# Before the Bell
 
[Play the offline board](play.html). Download the HTML, then open it in your browser.

The night clerk copied three paper tapes to find out whether she touched
pencil to paper before opening an old note. The clocks don't agree. She
won't certify more than the tapes actually say.

Run `python bell.py` for the puzzle. Use `python bell.py check DESK SHELF`
to try clock offsets (positive means fast). **First, find two valid
timelines that give opposite answers.** Then run `python bell.py seal`,
and check your guesses again with `--seal`.
 
For an alternate ending, select **B · Blue thread** on the board, or
use `python bell.py seal --lamp` and `check DESK SHELF --lamp`. Try to
keep both orders after opening that envelope, not just before.

The same bell was recorded by more than one clock. Multiple stamps for
that bell are one event, not several. The question is about the order
of two observed actions, not whether either one caused the other.

<details>
<summary>Solution and verification</summary>

The Desk is two minutes fast, so the pencil hit at 08:11.
The Shelf drawer can't be at or before entry, and the note can't be at
or after the bell. That leaves the Shelf zero, one, or two minutes fast.
One would put the pencil and note at the same time, against the rules.
Zero and two are both possible, and disagree about which came first.
The seal records the *same bell* on the Shelf at 08:15, so the Shelf is
two minutes fast and the note opened a minute before the pencil moved.
The clock comparison does not prove why the clerk wrote.
 
The blue-thread envelope instead establishes that the lamp lit at 08:09.
That minute was free in both original timelines, so both orders still fit.
The new tape contains real evidence, but not evidence that separates the answers.

`python bell.py audit` enumerates all 121 offset pairs per stage.
`python -B test_bell.py` independently enumerates true-time permutations
and tests the real command-line interface.

</details>
