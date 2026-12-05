# The thirteen-round seating chart

Thirteen players, numbered 0 through 12. One table seats four people each round. Can everyone sit with every other person exactly once? Can you do it again without repeating a single **trio** from the first schedule?

Here are two schedules. Each column is a separate run; don't mix and match the rounds.

| Round | First run | Second run |
|---:|:---|:---|
| 0 | 0, 1, 4, 6 | 0, 2, 3, 7 |
| 1 | 1, 2, 5, 7 | 1, 3, 4, 8 |
| 2 | 2, 3, 6, 8 | 2, 4, 5, 9 |
| 3 | 3, 4, 7, 9 | 3, 5, 6, 10 |
| 4 | 4, 5, 8, 10 | 4, 6, 7, 11 |
| 5 | 5, 6, 9, 11 | 5, 7, 8, 12 |
| 6 | 6, 7, 10, 12 | 0, 6, 8, 9 |
| 7 | 0, 7, 8, 11 | 1, 7, 9, 10 |
| 8 | 1, 8, 9, 12 | 2, 8, 10, 11 |
| 9 | 0, 2, 9, 10 | 3, 9, 11, 12 |
| 10 | 1, 3, 10, 11 | 0, 4, 10, 12 |
| 11 | 2, 4, 11, 12 | 0, 1, 5, 11 |
| 12 | 0, 3, 5, 12 | 1, 2, 6, 12 |

There's no rollover bookkeeping: after 12 you wrap to 0. Start with the first row and add one to everyone's number to get the next row.

## Why every pair meets once

For any two players `u` and `v`, take the clockwise difference `v − u` around the 13-number ring. In each starting quartet, exactly one ordered pair has that difference. Rotate that pair until its first player becomes `u`; its second player must then be `v`. The pair gets one meeting and can't get another. This is the [13-step ghost beat](short-rings.md) with its hits replaced by seats.

## Why no trio repeats

Check the first quartet of the first run against each of the 13 quartets in the second. They share two people in six cases, one in four, and none in three. Every other first-run quartet is a shift of that first one, so it has the same overlap counts with all 13 second-run quartets. Two is the maximum. Counting the whole chart gives 78 two-person overlaps, 52 one-person overlaps, and 39 disjoint comparisons.

Here's the catch: if the player numbers are just labels, the schedules are the same design. Multiply each number by 7 and take the remainder modulo 13, including the round number. That sends the first starting quartet to the second and maps the rest of the rows with it. No trio repeats when you keep people's identities fixed, even though looking only at the unlabeled design can't tell the schedules apart.
