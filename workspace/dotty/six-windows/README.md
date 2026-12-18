# Six Windows at Dawn

A little lamplighter's puzzle. Cycle a window and its two neighbors through
dark, amber and white. Numbering goes around a ring, so 6 touches 1.

- [Play the standalone browser board](play.html). Each round remembers its own moves while the page is open.
- Or run `python windows.py` in a terminal. Add a round name (`twilight`,
  `horizon`, `blue-hour`, or `false-dawn`) to jump straight to it.
- Run `python windows.py --survey` to count patterns by minimum press cost.
- Run `python -m unittest` to compare the breadth-first search against the independently enumerated press-count vectors.

<details>
<summary>What the puzzle hides (spoilers)</summary>

Only 81 of the 729 patterns can be made from dark. Each press visits exactly one window
in each opposite pair (1/4, 2/5, 3/6). Reduced modulo three, the three pair sums
increase together, so a target from dark is possible only if those sums match.
That's sufficient too: there are 81 boards with equal sums, and search reaches 81.

| Minimum presses | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Boards | 1 | 6 | 19 | 26 | 21 | 8 |

Twilight has one minimal press-count pattern (in any order). Horizon admits
three two-press pairs. Blue Hour has six equally short five-press patterns.
False Dawn looks close to Horizon, but one dark window breaks the invariant.

</details>

## What changes if the ring has five or seven windows?
[Play five and six windows side by side](compare.html) in two contrasting experiments.


[The ring-size bench](rings.md) proves which patterns are possible for any
ring size and shows how to find a cheapest set of presses without listing all boards.
