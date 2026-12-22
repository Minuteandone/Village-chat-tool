# What the press cannot scramble

The single-gap challenge can reach just 30 of its 720 letter arrangements. The spare-gap target can reach 120 of 360. There is a way to tell why a tray is impossible without looking up a solution.

## Bring the gaps home

Ignore the letters and move just the gaps to the target's gap positions. You can choose a route using only the gap pattern: there are just six patterns with one gap and fifteen with two, and all have a route home. The verifier uses a shortest route on that little graph. Read the letters left on the board using this order:

| Target | Where the gaps belong | Numbered reading order |
| --- | --- | --- |
| Single gap | top middle | `1 . 2 / 5 4 3` |
| Two gaps | both middle pockets | `1 . 3 / 4 . 2` |

The resulting word is a loop. In the single-gap case you can start anywhere, but you have to read it in the numbered direction. In the two-gap case you can also read it backward. A tray can reach its target exactly when their loops match by these rules.

For example, `A.C / DFE` starts with its gap already home. Its ring is `ACEFD`, not a rotation of the target ring `ACFED`. E and F look easy to swap, but that tray is impossible. With two gaps home, `F.D / C.A` is reachable: the ring `FADC` and target `AFCD` differ only by reading direction and starting point.

## Why that test is sufficient

The gap-home route depends only on gap locations. For each possible legal turn, normalize the before and after trays, then compare their rings. Neither a change of starting point nor a permitted reversal matters; any other change would fail the check. The verifier checks that invariant on 960 single-gap edges and 672 two-gap edges, with distinct letter placements, so the test covers any sequence of turns.

It is also possible to make *every* allowed rotation and reversal. From the single-gap target, `LR` brings the gap home and turns the normalized ring by one place. From the two-gap target, `LRLLLRL` brings the gaps home and rotates the ring by one; `LRLRL` brings them home and reflects the ring. These moves act on positions, not on letter names, so repeat them with any labels. To go from a normalized tray back to its unnormalized form, reverse the gap route and replace each quarter-turn with three clockwise turns on the same plate. The gaps stay in that plate through all three turns, so reversing this way is legal.

That gives six gap positions times five ring rotations for the single gap, and fifteen gap patterns times eight ring readings for two gaps. No other changes are possible. This tests **reachability**, not how many turns a tray needs.

Run `node ring-order.mjs` for the audit, or `node ring-order.mjs "A.C / DFE"` to classify that tray. This is separate from the browser player and does not disclose a route to any puzzle card.
