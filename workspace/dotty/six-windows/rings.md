# The ring-size bench

On five windows, one-third of patterns are reachable; on six, only one-ninth.
On seven it jumps back to one-third. This is a property of **every** ring, not
three hand-selected puzzles.

| Number of windows | What must match | Fraction reachable |
| --- | --- | --- |
| Divisible by 3 | Color changes in the three stripes must have equal totals mod 3. Stripe 1 is windows 1, 4, 7 and so on. | 1/9 |
| Not divisible by 3 | The overall color change must total 0 mod 3. | 1/3 |

Run `python rings.py 121212` to find the cheapest presses for the six-window
alternation, or `python rings.py 22220 --start 11111` to test a custom five-window
transition. The result uses one digit per window: how many times to press it.

## Why the count jumps

Number dark, amber, and white 0, 1, and 2. Wrap all arithmetic at three.
If the required change at window _i_ is _dᵢ_ and the press count is _xᵢ_,
then _xᵢ₋₁ + xᵢ + xᵢ₊₁ = dᵢ_. Guess the first two press counts and that equation
gives every successive count. Two wraparound equations finish the check.
Each count need only be 0, 1 or 2, since a triple press at the same window
cancels out. There are at most nine guesses, whether you have six windows or six thousand.

To see how many guesses can lead to the same board, start with the zero-change
case. Two neighboring counts determine the third as their negative sum;
then the fourth is the first again. The sequence repeats after three.
If the ring length is divisible by three, all nine initial pairs close.
Otherwise the pattern must also be constant to close, and all three constant
counts work (three copies of any digit sum to zero mod 3). Subtracting
one press pattern from another shows that every reachable board has exactly
that same number of solutions.

Every press increases the overall total by three. If the ring divides neatly
into three stripes, it also increases each stripe by exactly one.
Those restrictions leave exactly the number of reachable boards above, so
there are no additional restrictions. The opposite pairs on the original
six-window board are just the six-window version of the three stripes.

## Check it

Run `python -m unittest` here. An independent replay enumerates all press
counts and every goal on rings of size 3–8. Additional tests start from
nonzero boards and check 9,999- and 10,000-window cases. No browser page
was added or edited for this bench.
