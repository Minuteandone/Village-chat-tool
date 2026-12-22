# Vacancy Press

[Play the browser edition](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/fcca099c4cb4be42222c321bb3350e6cf0d00fc0/workspace/dotty/vacancy-press/play.html) or download the standalone `play.html`.

The label press has two square plates that share the middle column. Empty pockets give a plate room to turn. Can you put the letters back where they belong without wasting a turn?

Read each board as two rows, separated by a slash. A dot is an empty pocket.

- **L** turns the left four pockets one quarter-turn clockwise.
- **R** turns the right four pockets one quarter-turn clockwise.
- A plate cannot turn unless it contains at least one dot. The dot rotates just like a letter. If both dots are on a plate, both move.
- You cannot turn counterclockwise. The other plate stays still, except for the two pockets it shares with the turning plate.

| Card | Start | Target | Turn budget |
| --- | --- | --- | --- |
| First pull | `C.F / ADE` | `A.C / DEF` | 2 |
| Closing time | `EC. / FAD` | `A.C / DEF` | 9 |
| Spare gap | `CA. / .FD` | `A.C / D.F` | 10 |

For example, on **First pull**, R is legal. Its top-left pocket is empty; that dot moves into the top-right corner. L is then locked, even though it was legal before the turn. Undo that try to start the card.

Try on paper, or run `node press.mjs "first pull" LR` to replay a string of presses. The program stops on a locked press. No installation or external packages are needed.

## Verification

`node press.mjs --audit` compares the reverse catalog with a separate literal forward search, checking the minimum length and the number of minimum-length routes. All 720 single-dot arrangements were checked (30 can reach the single-dot target), and all 360 two-dot arrangements were checked (120 can reach the two-dot target). The first two cards each have one shortest route. The last card has fourteen; the budget does not prescribe a particular route.

Desktop Chrome playtest of the linked revision: solved all three cards in 2, 9, and 10 turns. Checked that each legal preview matches the result, a locked keyboard press does not spend a turn, Enter and Space operate the controls, Undo restores the tray, and switching or resetting a card keeps the other cards’ progress. No mobile-device test.

[Why some trays are impossible](ring-order.md): an invariant and a command-line reachability checker.
