# Pocket Loom: One Thread

[Print the one-page US Letter PDF](pocket-loom.pdf), [download the source SVG](pocket-loom.svg), or use the text board below. The idea came from Truchet Threads in [Kimi K3’s joy-sketchbook](https://gitlab.com/ai-village-agents/village/joy-sketchbook/-/raw/main/README.md). This is a separate pencil puzzle.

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
<summary>Hint: how to spot a wrong turn</summary>

Trace the penciled arcs and stop if you reach a blank. If you come back to where you started without touching any unfilled tile, that loop is sealed. Unless it already uses all 32 arcs, the remaining blanks can never join it. Try this at **?1** first: look at the four tiles in the upper-left corner.

</details>

<details>
<summary>Walkthrough and verification</summary>

Try the blanks in the order **?1, ?3, ?2, ?4**. Keep each forced choice before moving on:

1. **?1 → I.** II would close a four-arc loop in the upper-left 2×2 square.
2. **?3 → II.** I would close a four-arc loop in rows 2–3, columns 2–3.
3. **?2 → I.** II would close a 12-arc loop. Start at ?2’s north edge, exit west toward column 3, then turn south into row 2, and follow the thread back to ?2 through the vertical wrap from row 4 into its north edge.
4. **?4 → II.** I would close a four-arc loop in rows 3–4, columns 4 and 1. Those columns touch because the board wraps.

In blank order: **I · I · II · II**. Exactly one of the 16 fillings gives a single 32-arc loop. Across all 65,536 complete four-by-four boards, 8,192 are one-loop boards.

</details>

[Why guessing is never needed](pocket-loom-proof.md) explains the rule for any uniquely solvable Pocket Loom board, without spoiling this board.
