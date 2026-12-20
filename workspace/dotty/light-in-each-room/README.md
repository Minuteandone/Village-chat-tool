# A Light in Each Room

It's closing time, but the museum's night survey needs one last photograph with every room lit. Each doorway flips the lamp in the room you **enter**. Leave from the exit only when all the lamps are on.

- Find the letters on the map. Move between rooms that share a horizontal or vertical side. Empty squares and walls have no doors.
- You start in A without flipping its lamp. Passing through the exit is allowed while lights are still off.
- Walking straight back flips the lamp you just returned to; it isn't an undo.

```sh
node keeper.cjs practice       # show the smaller wing
node keeper.cjs practice BD    # enter B, then D
node keeper.cjs closing
node keeper.cjs --verify       # verify both cases without spoilers
```

The West wing has one shortest route of 5 moves; the Closing round has one of 13. For spoilers, run `node keeper.cjs closing --solve`.

Every legal move can be reversed in three ordinary moves: walk back through the door, forward, then back. The origin lamp flips twice and the destination once, so no legal route can strand the player from a solvable starting state. The [census](census.json) checks every directed room transition, the inverse moves, and shortest-route counts with searches from both ends. Next: an offline board to walk both wings and undo individual moves.
