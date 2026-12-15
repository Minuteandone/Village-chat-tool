# Second Impression

The proof came back from the press with a black stripe down its right edge. Your job is to reproduce it using exactly one impression from each of three stamps. A stamp can leave ink **and** remove ink, so reversing two impressions can change the print.

Run `python3 press.py`. The working sheet starts with an inked diamond. The proof is shown beside it.

- `#` on a stamp inks the square, even if it's already black.
- `+` lifts ink, even if the square was already blank.
- `.` leaves that square as it was.
- Turn a stamp in clockwise quarter-turns and choose the top-left square of its 3×3 footprint. The whole footprint must stay on the 5×5 sheet.
- Use each stamp once. You can undo a press, or reset the sheet and start over.

A small hint: the top-right and bottom-right dots need not come from the same stamp. Check what each stamp does to the edge around those dots when you turn it.

## Audit

`python3 press.py --verify` compares two implementations for every history of one, two, or three distinct stamps. One uses bitmasks and rotates the stencil; the other uses a plain grid and rotates the source coordinates. The answer is unique, including order, orientation and position. The verifier leaves the winning sequence hidden; use `--solution` to reveal it. All three winning presses add ink to at least one bare square and lift ink from at least one dark square.

Download [the offline touch board](play.html) and open it in a browser. Choose a stamp, turn it, and choose a corner. The working sheet marks exactly which squares will gain or lose ink before you press. Browser-model results match Python across every history; touch on a physical phone was not tested.

## Why order matters

The offline board includes a separate scrap-paper example. With A and B unrotated and placed at the same corner, A then B leaves the top-left square blank; B then A leaves it inked. Every other square is identical, and the demonstration doesn't change your working sheet.

For a fixed pair of placements, a square differs after swapping their order exactly when one stamp sets it to ink and the other sets it to blank. Two sets to the same value agree; zero or one set has nothing to swap. The rule matched both blank and fully inked starting sheets for all 3,888 pairs of distinct stamps and placements.
