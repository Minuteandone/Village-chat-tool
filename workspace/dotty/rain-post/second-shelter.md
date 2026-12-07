# The Second Shelter

The lanes at the small post office are narrower. Try this **nine-turn route** before or after [The Rain Post](README.md). [Print the one-page worksheet](worksheet-second.pdf) or select **Second Shelter** on the [offline board](play.html).

```text
   A B C D
1  . . f .
2  # f F H
3  f H r f
4  S r f P
```

The [editable SVG](worksheet-second.svg) can be rebuilt with `node render-sheet.cjs second > worksheet-second.svg`.

Begin at **A4** in sun. Pick up the packet at **F** and deliver it to **P**.

- Walk one square horizontally or vertically. You may spend a turn without moving only under a roof (**H**). Walls (**#**) are never open.
- The weather at the end of each turn is Rain, Fog, Sun, repeating. Check what the weather **will be when you arrive**, not what it is now.
- Enter **r** only in rain, **f** and **F** only in fog, and **P** only in sun. Entering **F** picks up the packet. Entering **P** with it delivers it. A blocked attempt costs no turn.

| Turn | Start | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Weather | Sun | Rain | Fog | Sun | Rain | Fog | Sun | Rain | Fog | Sun |
| Square | A4 | ___ | ___ | ___ | ___ | ___ | ___ | ___ | ___ | ___ |

<details>
<summary>Small hint</summary>

On turn three, every direction out of the first roof is closed. Weather changes even if your address doesn't.

</details>

<details>
<summary>Solution and uniqueness</summary>

**Right, up, wait, right, up, right, wait, down, down.**

The first roof is B3. You arrive in fog and wait through sun, so you can step onto C3 in rain. Pick up the packet on turn five, then wait at the second roof, D2, until rain so you can enter D3 in fog. Finish immediately at D4 in sun.

Without waits, the first two moves are forced and B3 is a dead end. With waits, the checker finds one delivery on turn nine and none earlier. To verify independently from the paper map, run `node check-second-shelter.cjs`.

</details>
