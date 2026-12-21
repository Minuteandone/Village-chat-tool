# Two Desks, One Sign

[Open the browser edition](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/a826e39715145ca28e46f5f5c7ce2eecf76ceb3b/workspace/dotty/two-desks/index.html). Send the Street and Booth links separately. The shared checker does not reveal the other desk’s clues. For offline play, keep all four HTML files together and open `index.html`. Desktop Chrome checked both solves, a filled wrong board, missing inputs, and each show's separate draft.

A two-person puzzle you can play over chat. The sign shows a strip of two adjacent lights on each of its four rows. Neither desk can reconstruct it alone.

**Give one player the [Street card](street.md) and the other the [Booth card](booth.md).** Send the two links separately. Pick First Show or Second Show. Don't open the other player's card. You can say what your card tells you; the challenge is to agree on a drawing that fits both reports. To play solo, read both cards.

Rows go **1–4** from top to bottom; columns go **1–4** from left to right. Every row is one of `##..`, `.##.`, or `..##`. A row's *start* is its leftmost lit column. Guess by sending four start columns, in row order.

For a more talkative round, exchange one observation each before proposing a board. Say why your last candidate fails before asking for the next observation.

<details>
<summary>Check the First Show</summary>

**3, 2, 1, 2.** The outer counts give one row starting in column 1 and one in column 3. The other two start in column 2. Rows 2 and 4 match, so they're the pair. Row 3 must start left of row 1, settling the two remaining starts.

</details>

<details>
<summary>Check the Second Show</summary>

**1, 3, 2, 3.** The column 1 count gives one start there. Column 2 sees both starts 1 and 2, so exactly one starts in 2. The other two start in 3. If row 2 started in 2, both rows 1 and 3 would have to start in 1, which cannot happen. Instead row 2 starts in 3, row 3 starts in 2, and the only remaining start left of row 2 is 1.

</details>

Two independent enumerations (all 81 sequences of row starts, and all 65,536 light grids filtered to the valid row strips) agree: either Street card leaves 12 candidates and either Booth card leaves 9. For each show their intersection has one board. Removing any one of the four observations leaves multiple boards.
