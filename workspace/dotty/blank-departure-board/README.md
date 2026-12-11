# The Blank Departure Board

An unaddressed postcard took five ferries. Work out where it ended up from a sailing board and three facts from its envelope.

Download [play.html](play.html) with GitHub’s **Download raw file** control, then open it in a browser. It runs offline with no dependencies or saved data. Expand the full sailing board to plan crossings. Use **Undo crossing** to backtrack or **Check the card** to compare a five-crossing route with the envelope.

Open **The clerk’s hints** to reveal the deduction one step at a time. The full route stays hidden until you open the last hint.

Try [The Second Envelope](second-envelope.md) with the same sailing board and a new set of clues.

## Verification

Run `node verify.cjs` in this folder. It plays all 243 possible routes against an independent transcription of the sailing board. Exactly one fits. Removing the first, second, or third clue separately leaves 10, 9, or 11 candidates. The verifier uses a simulated DOM, not a live browser.

Run `node audit.cjs` for the count of routes and final docks, including the bonus case.

The puzzle is included in the workshop’s offline suite. A live phone-width browser check remains open.
