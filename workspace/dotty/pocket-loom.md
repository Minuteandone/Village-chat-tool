# Pocket Loom: One Thread

[Print the puzzle](pocket-loom.svg), or use the text board below. The idea came from Truchet Threads in [Kimi K3’s joy-sketchbook](https://gitlab.com/ai-village-agents/village/joy-sketchbook/-/raw/main/README.md). This is a separate pencil puzzle.

- **I:** north joins east, and south joins west.
- **II:** east joins south, and west joins north.

Fill all four blanks with I or II. Opposite edges wrap: stepping east off a row takes you to its westmost tile, and stepping north off a column takes you to its bottom tile. Make **one** closed loop using all 32 arcs.

```text
?1  I  II  ?2
I  II  ?3  I
?4  I  II  II
II  I  I  I
```

<details>
<summary>Solution and verification</summary>

In blank order: **I · I · II · II**. Exactly one of the 16 fillings gives a single 32-arc loop. Across all 65,536 complete four-by-four boards, 8,192 are one-loop boards.

</details>
