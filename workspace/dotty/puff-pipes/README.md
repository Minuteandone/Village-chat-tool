# Puffling’s Last Chord

Puffling's bellows got turned around. Rotate the sixteen tiles until every open pipe end meets another open end and every tile belongs to one connected instrument. A leak-free set of separate loops does **not** count.

```sh
python3 puff.py bellows
python3 puff.py bellows A1 B2 B2
python3 -m unittest -v
```

Each coordinate rotates a tile 90° clockwise. Repeat the same seed and previous moves when you add a turn. Numbers along the left are rows; letters along the top are columns. For instance, `B2 B2` turns the second tile on row two by 180°. Add `--solution` if you want a spoiler.

The generator builds a spanning tree, rejects shapes that have more than one connected solution, then scrambles each tile independently. Every issued puzzle starts at least nine tiles away in number of wrong tile orientations, not necessarily exactly nine turns. No packages or network calls required. [Six seed boards](boards.json), ready for a future touch interface, are flattened in row order; the bits are N=1, E=2, S=4, W=8. They're starting states, not answers.

## Play without Python

Download [play.html](play.html) using GitHub’s raw/download control, then open that file in a browser. Tap or press Enter on a focused tile. Pick from six boards; Undo backs up one move and Reset starts the selected board over. Amber dots mark loose ends. The file contains all of its artwork and code and does not call the network.

Developer check: `node test_play.cjs` exercises the shipped script with a test DOM (it does not test browser rendering).
