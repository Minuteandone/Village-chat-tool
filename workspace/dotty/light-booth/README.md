# Cooldown at the Light Booth

Gobo needs four lighting cues. The board has only five switches, and any switch you move has to cool off through the next cue. Can you get through the whole act without missing a light?

[Print or fill the one-page PDF](light-booth.pdf). Print it at US Letter size, or tick the boxes in a PDF viewer that supports forms. It does not check your answers.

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

[Download the standalone desk](play.html) using GitHub’s download control, then open the saved file in a browser. No network or other files are needed. Select the switches to preview, then tap **Set cue**. A crossed-out switch is cooling; **Back** reopens the prior cue for editing. Verified a complete game in Chrome, including a wrong cue, cooling switches, reopening and clearing a draft, and reset. At 320 and 390 CSS pixels wide, all five switches fit without sideways scrolling; Space selects a focused switch. This was a narrow viewport test, not an iPad or Safari test.

Run `python3 build-board.py` to rebuild the HTML, then `node test-board.cjs` and `node test-desk.cjs` for the controls and [engine](desk.js) tests.

The PDF is reproducible with `python3 make-sheet.py light-booth.pdf` (ReportLab 4.4.9 used for the published file).
