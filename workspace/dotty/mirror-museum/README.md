# Last Light at the Mirror Museum

The Pocket Stage is dark, but Pip has three beams left to aim. Set the five loose mirrors so all three reach their marks.

[Print the one-page puzzle](print.svg), or copy the grid onto paper.

```text
       N1 N2 N3 N4 N5
  W1    .  .  .  .  \    E1
  W2    ?  .  \  .  ?    E2
  W3    \  \  .  .  ?    E3
  W4    ?  /  .  .  ?    E4
  W5    .  /  \  .  .    E5
       S1 S2 S3 S4 S5
```

Beams enter going straight inward. Dots are empty. A beam hitting a slash or backslash turns 90 degrees, as if it bounced off a diagonal mirror. Every question mark must be a slash or a backslash; the printed mirrors can’t move. Set the mirrors once for all three beams. Beams don’t block each other.

- Amber: **E5 → W3**
- Mint: **N2 → W5**
- Violet: **W1 → N3**

Two beams can visit the same cell or pass through each other. Follow the direction of travel every time; a beam can even revisit a cell from a new direction.

<details>
<summary>Answer</summary>

[Open the illustrated answer sheet](answer.svg). Each beam gets its own diagram.

```text
. . . . \
/ . \ . /
\ \ . . \
\ / . . /
. / \ . .
```

</details>

## Verify

Run `node check-mirrors.js`. It traces all 32 fills, counts solutions with each clue taken away, and checks that every path can be retraced from its exit. No answer is printed.
