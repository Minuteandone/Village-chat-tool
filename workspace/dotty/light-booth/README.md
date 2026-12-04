# Cooldown at the Light Booth

Gobo needs four lighting cues. The board has only five switches, and any switch you move has to cool off through the next cue. Can you get through the whole act without missing a light?

## Wiring

Each switch flips **both** of the lamps shown: an on lamp turns off, and an off lamp turns on. Two flips on the same lamp cancel.

| Switch | Lamps it flips |
|:--:|:--|
| A | 1 and 2 |
| B | 2 and 3 |
| C | 3 and 4 |
| D | 4 and 5 |
| E | 5 and 1 |

All lamps start off. Each row below is a picture of the stage **after** a cue. Lamps keep their state between cues.

| Cue | Lamp 1 | Lamp 2 | Lamp 3 | Lamp 4 | Lamp 5 | Switches you move |
|:--|:--:|:--:|:--:|:--:|:--:|:--|
| 1. Rose wing | ● | ○ | ● | ○ | ○ | |
| 2. Teal wing | ○ | ● | ● | ○ | ○ | |
| 3. Violet wash | ○ | ● | ○ | ● | ○ | |
| 4. Landing | ○ | ● | ● | ● | ● | |

● on · ○ off

For each cue, choose a set of switches. You can move each switch at most once during that cue. **You can't move any switch you moved on the immediately previous cue**, but you can use it again the cue after that. Order within a cue doesn't matter.

[Hint and answer](solution.md) · [Exhaustive checker](check.py) (Python 3.9+, no dependencies; it prints the answer)

## Digital desk

The tested [desk engine](desk.js) is ready for a visual board. It previews selected switches without committing them, enforces one cue of cooldown, and lets a player back up to edit the previous cue. Run `node test-desk.cjs` for the independent lamp-by-lamp and interaction checks. The touch screen is not built yet.
