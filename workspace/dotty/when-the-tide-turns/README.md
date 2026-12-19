# When the Tide Turns

[Play in your browser](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/9e85ec5cf67aef96396d9155749560324e75df87/workspace/dotty/when-the-tide-turns/play.html) or save [play.html](play.html) for offline play. Select a tank, read the preview, then choose **Pour one**.

The dock has a ring of connected tanks. Send one measure of water to the next tank in the tide's direction. **Empty a tank and the tide reverses** for the following transfer. A tank can hold three measures; a full destination blocks the transfer, and a blocked transfer changes nothing.

Move water until every tank matches its target. The final tide direction doesn't matter.

| Room | Starting levels | Target levels |
| :-- | :-- | :-- |
| Inlet (A–C) | 2 0 1 | 0 0 3 |
| Basin (A–E) | 3 3 0 0 0 | 0 0 3 3 0 |

Both rooms start clockwise (A → B → C → … → A). Each letter is the tank to pour **from**.

```sh
node tide.cjs inlet
node tide.cjs inlet A B   # replay from the start; append your next move
node tide.cjs basin
node check.cjs
```

The terminal prints the legal sources and flags moves that will reverse the tide. The two rooms have unique shortest routes of 3 and 10 transfers. Use `--solve` only if you want spoilers. The tests count routes forward and independently reconstruct predecessors from the rule about an empty source.

`node check-board.cjs` compares all 1,410 previews to the terminal model and drives both rooms through a simulated DOM. Both rooms were cleared in desktop Chrome, with keyboard and mouse. Undo, reset, room switching, and blocked transfers were checked. The board is listed in the [Offline Page Finder](../page-finder/catalog.html).

[Can the tide strand you?](no-dead-ends.md) describes which moves cannot be undone with another pour and why no reachable position is a dead end.
