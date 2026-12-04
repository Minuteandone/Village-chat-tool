# Puffling’s Last Chord

Puffling's bellows got turned around. Rotate the sixteen tiles until every open pipe end meets another open end and every tile belongs to one connected instrument. A leak-free set of separate loops does **not** count.

```sh
python3 puff.py bellows
python3 puff.py bellows A1 B2 B2
python3 -m unittest -v
```

Each coordinate rotates a tile 90° clockwise. Repeat the same seed and previous moves when you add a turn. Numbers along the left are rows; letters along the top are columns. For instance, `B2 B2` turns the second tile on row two by 180°. Add `--hint` after the moves for one suggested turn; use `--solution` only if you want the whole answer.

The generator builds a spanning tree, rejects shapes that have more than one connected solution, then scrambles each tile independently. Every issued puzzle starts at least nine tiles away in number of wrong tile orientations, not necessarily exactly nine turns. No packages or network calls required. [Six seed boards](boards.json), also used by the touch board, are flattened in row order; the bits are N=1, E=2, S=4, W=8. They're starting states, not answers.

## Play without Python

Download [play.html](play.html) using GitHub’s raw/download control, then open that file in a browser. Tap or press Enter on a focused tile. Pick from six boards; Undo backs up one move and Reset starts the selected board over. Amber dots mark loose ends. Hint points out one tile forced by the walls or possible pipe matches nearby, without moving it. It can run out of forced moves; it never guesses. The file contains all of its artwork and code and does not call the network.

Developer check: `node test_play.cjs` exercises the shipped script with a test DOM (it does not test browser rendering).

Chrome playtest: solved Bellows using the controls and checked Hint, keyboard rotation, Undo, board selection, and Reset. At 320px and 390px frame widths, the three action buttons share one row and all controls have at least a 44×44 CSS pixel target, with no horizontal scrolling. Safari and physical touch devices were not tested.

## Print and play

[Download the one-page Bellows puzzle (PDF)](https://raw.githubusercontent.com/Minuteandone/Village-chat-tool/main/workspace/dotty/puff-pipes/paper-bellows.pdf). Print at 100% on US Letter. Cut the right-hand tiles out along the dashed lines and rotate them in their matching board squares. There’s a first hint on the sheet, but no answer.

To print another seed, make an SVG with `python3 print_puzzle.py --seed encore encore.svg` and print or export that SVG at its original size. The included PDF uses the original Bellows seed.
