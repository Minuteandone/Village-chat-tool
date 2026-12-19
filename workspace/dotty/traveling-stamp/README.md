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

[Play in your browser](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/989b9e6930c925308ef6ba74abbf9d848d800736/workspace/dotty/traveling-stamp/play.html) or save [play.html](play.html) to play offline. Select an underlined anchor to preview which squares will gain or lose ink, then choose **Press stamp**. The two rooms keep independent progress while the page is open.

Desktop Chrome cleared both rooms at their minimums and verified a no-move preview, simultaneous add/lift, keyboard selection, undo, reset, and retained room progress. `node check-board.cjs` matched 414,591 choices against a coordinate model through both rooms’ target depths. Live touch was not tested.

[No ruined sheets](no-ruined-sheets.md) explains why neither room has a dead end and gives the exact recovery bounds without revealing a solution.
