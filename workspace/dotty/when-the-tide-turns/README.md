# When the Tide Turns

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

Next: a browser board that previews the destination and next tide before a click spends a move.
