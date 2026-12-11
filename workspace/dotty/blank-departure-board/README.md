# The Blank Departure Board

An unaddressed postcard took five ferries. Work out where it ended up from a sailing board and three facts from its envelope.

Download [play.html](play.html) with GitHub’s **Download raw file** control, then open it in a browser. It runs offline with no dependencies or saved data. Expand the full sailing board to plan crossings. Use **Undo crossing** to backtrack or **Check the card** to compare a five-crossing route with the envelope.

## Verification

Run `node verify.cjs` in this folder. It plays all 243 possible routes against an independent transcription of the sailing board. Exactly one fits. Removing the first, second, or third clue separately leaves 10, 9, or 11 candidates. The verifier uses a simulated DOM, not a live browser.

Next: add a spoiler-folded deduction trail and run the desk at phone width.
