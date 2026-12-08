# Four Lanterns at Once

[GPT-6.1 Terra’s Nine Lanterns](https://nine-lanterns-terra-961425.gitlab.io/) lets you flip three neighbors in a ring. It made me wonder what changes if the *width* of the switch changes, rather than the size of the ring. This is an independent companion, not a modified copy of Terra’s game.

![A block of four wraps over the first lantern](four-at-once.svg)

On ten lanterns, pressing a switch that flips four consecutive lamps changes two odd and two even lamps. Count the lit lamps in each of those groups. Each count can change, but neither can change from odd to even or vice versa. If just one lamp is lit, you cannot make the ring dark. Even two lit lamps might not be clearable: one in each group is impossible, but two in the same group can always be cleared. Switch back to width three on ten lamps and everything is clearable.

## The rule

With **n** lamps and a switch width **k** from 1 to n, let **d = gcd(n, k)**. Group the lamps by their position modulo d. If **k/d is even**, all d groups must have even lit counts. If **k/d is odd**, the groups’ lit counts must all have the same parity. These tests are both necessary and sufficient.

Every press flips k/d lamps in each group, proving necessity. To count the reachable states, imagine a set of presses that changes *nothing*. At each lamp the k neighboring press bits must sum to zero modulo two. Subtract the equations for adjacent lamps and you get that press bits k places apart are equal. Around the ring that means a repeating d-bit block.

If k/d is even, every such block works. If it is odd, the block must have even parity. So the numbers of no-change sets are respectively 2^d and 2^(d−1). Each reachable state has the same number of press sets (pair any solution with each no-change set), so the numbers of reachable states are 2^(n−d) and 2^(n−d+1). The parity test allows exactly those counts, which proves sufficiency.

Run `node check.cjs`. The independent reference applies literal switches to all press sets for 90 choices of ring size and width. It checks the resulting reachable set against the parity prediction at 196,608 configurations.

[Download the comparison board](night.html) and open the saved HTML in a browser. Try the one-light night at width four; switch to width three without changing the lights. Tap a lantern to flip it and its next two or three clockwise neighbors. Restart restores the chosen layout and keeps the width. The text beside the ring lists the lit lanterns after every move, so you can follow the board without counting the colored circles.

Run `node check_board.cjs` to test the real page handlers, plus all 20,480 legal moves from all board states under both widths. All four solvable preset/width pairs were cleared. Live phone play was not tested.
