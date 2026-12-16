# Turn Three
 
[Play offline](play.html). Download this single HTML file and open it in a browser. It includes both trays and previews every move.
Try the [impossible-tray challenge](challenge.html) for six positions that look easier or harder than they really are.

Five letter tiles sit in a loop. Only three fit under the flip handle. Put the letters in order, all with their fronts showing:

```
[A+ B+ C+] D+ E+
```

Run `python tray.py`. Brackets here mark the handle's fixed window (the first three slots); the terminal marks it with a divider. A plus is a front and a minus is a back.

- **L** rolls everything left one slot, wrapping the first tile to the end. **R** rolls the other way.
- **F** flips the packet under the handle end over end: `[A+ B+ C+] D+ E+` becomes `[C− B− A−] D+ E+`. No tiles move outside the window.
- **U** undoes one move. **X** resets the tray. **Q** quits.

Try `python tray.py --practice` for a shorter tray. The same controls work in both.

<details>
<summary>How to tell when a tray is impossible (no route spoilers)</summary>

A roll cycles all five tiles. That's four swaps, so it doesn't change the oddness of the letter order. A flip swaps the two outer letters and changes the face of three tiles. Thus it changes the oddness of the order and of the count of backs together.

If the order and the number of backs disagree in parity, the tray can't be sorted. For example, the right order with exactly one back showing is impossible. With five tiles, the other 1,920 positions are all reachable: `python check_tray.py` checks every position against an independent signed-tile model.

</details>

<details>
<summary>Shortest route length (spoiler)</summary>

The main tray has one shortest route in 16 moves. Practice has one shortest route in two moves. Add `--audit` to see the corresponding route.

</details>
