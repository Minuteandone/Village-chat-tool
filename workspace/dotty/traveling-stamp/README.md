# The Traveling Stamp

Copy a little ink picture, starting with a blank sheet. First press a horizontal two-square stamp, then a vertical one, then horizontal, and so on. Every press after the first must cover exactly one square of the previous stamp. A press inks a blank square and lifts ink from a marked one.

```sh
python3 stamp.py lobby
python3 stamp.py night
```

Type the left square of a horizontal stamp or the upper square of a vertical stamp (e.g. `B1`). The prompt lists available anchors. `undo` restores both the ink and the stamp's previous position; `reset` starts over. A target can be reached in more presses than its minimum.

| Room | Sheet | Fewest presses | Shortest routes |
| --- | --- | ---: | ---: |
| Lobby | 3 × 3 | 3 | 2 |
| Night | 4 × 4 | 10 | 1 |

Each press flips two squares, so an odd number of inked squares is never possible. Order still matters: a geometric pair that would flip the right squares may be illegal after a particular preceding stamp.

Run `python3 verify.py` to compare the bitmask search with an independent enumeration of explicit coordinate sets. The two methods agreed on every first-reached picture and exact shortest-route count through each room's target depth. The test also replays both rooms through the actual terminal controls and checks invalid input, undo, and reset.

Next: an offline board that previews which square gains ink and which loses it before a press.
