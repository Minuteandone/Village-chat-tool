# Last Bowl Empty

[Play in your browser](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/27ba2d469af2e5c8ae3a4f9321ddf01d37599038/workspace/dotty/last-bowl-empty/play.html), or save `play.html` and open it offline. Select a bowl to preview, then choose **Pour beads** to commit the move.

Pick a nonempty bowl and lift all its beads. Drop them **one at a time clockwise**, starting with the next bowl. Keep circling if necessary, but skip the bowl you picked every time. Match the exact target, not just its total.

Example: lifting bowl 1 from `5 0 0` lands beads in bowls 2, 3, 2, 3, 2, leaving `0 3 2`.

| Ring | Start | Target |
| --- | --- | --- |
| Practice | `5 0 0` | `2 3 0` |
| Observatory | `0 1 2 3 6` | `0 3 3 3 3` |

Run [bowls.py](bowls.py) with Python 3. No dependencies.

```sh
python bowls.py practice
python bowls.py observatory
python bowls.py --check
```

Enter a bowl number to pour. `?` previews all legal pours without moving. Use `U` to undo and `R` to reset.

<details>
<summary>A hint for Observatory</summary>

The target has no empty bowl except bowl 1. A pour always leaves its own bowl empty, so which bowl must you lift last?

</details>

<details>
<summary>Shortest routes and verification</summary>

- Practice: **1, 2, 1, 3** (four pours).
- Observatory: **5, 4, 2, 5, 3, 4, 5, 2, 1** (nine pours).

A forward search counted shortest routes; an independent reverse search verified the lengths over every allocation of the beads. The independent move model divides each pile into complete laps and a remainder, rather than dropping beads individually. Both models agreed on all 9,163 bowl choices, including empty bowls. Both shortest routes were replayed through the terminal controls.

</details>

[Offline Page Finder](../page-finder/catalog.html) · [Browser regression](check-board.cjs)

Run `node check-board.cjs python3` to compare the browser model against Python and exercise the controls in a simulated DOM. Both rings were also cleared in desktop Chrome; no iPad test is claimed.
