# One Flag at Dusk

The ferry clerk knows which seal is on the letter but not which dock will get it. Every dock knows the two possible seals it can receive, but doesn't know which one the clerk has. Send one flag so the dock can tell.

Build a little codebook: assign each seal a flag. You **can** reuse a flag at different seals, as long as no dock has to choose between two seals assigned that flag. You assign the flags before you know which letter is going out. The goal is to clear every possible delivery, not just one.

## Play

[Download the touch map](harbor.html) and open the saved HTML in a browser. Tap a seal to cycle its flag. Lines show which seals a dock might see; a dashed line means a dock can’t distinguish that pair. The list at right gives the same information in words. Dispatch checks the whole harbor. Once it clears, play the receiver: look up the signal in your codebook and pick one of that dock’s two possible seals. Each dock gets both seals once. Changing a flag clears that round of deliveries.

### Terminal

Run `python3 flags.py 1` for Tidal Bridge, `python3 flags.py 2` for Breakwater, or `python3 flags.py 3` for Customs Wheel. Type one digit per seal in the printed order. Spaces are OK. Every failed dispatch names a dock and shows what its receiver actually saw. Type `q` to leave.

Try this mental warm-up: if one dock could see A or B, and another B or C, A and C can share a flag. What changes if a third dock sees A or C?

Run `python3 -B -m unittest -q` to check gameplay and minimum budgets. The verifier builds a receiver's lookup table independently and checks all 5,231 candidate codebooks. There are successful codebooks at the printed budgets of 2, 3, and 4, but none below them.

Build the map with `python3 -B make_map.py`. `node test_map.cjs` tries all 4,403 codebooks at the three room budgets using the page’s actual controls and a simulated DOM. It also plays all 42 receiver prompts, checks wrong guesses and retries, and verifies that resets or flag changes discard the old delivery. The touch layout has not been verified on a phone.
