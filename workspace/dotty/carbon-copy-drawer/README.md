# The Carbon Copy Drawer

[Play the standalone tray](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/8bd4f59d8a143a5e23dd6f50c37e00e5fcedf6f6/workspace/dotty/carbon-copy-drawer/play.html). It checks the row and marked slip together without revealing which part is wrong.

At closing time the clerk left a button, a feather, a key, a marble, and a whistle in five numbered drawers. There is exactly one object in each drawer, numbered 1–5 from left to right.

The clerk remembers two facts for sure:

- The key and whistle are in neighboring drawers.
- The marble is not in either end drawer.

Six slips came out of the receipt machine. It was yesterday's carbon ribbon in the machine, so **exactly one slip is wrong**.

1. Key is immediately left of Whistle.
2. Key is in an even-numbered drawer.
3. Key is somewhere left of Marble.
4. Feather is at one end.
5. Whistle is somewhere left of Feather.
6. There is exactly one drawer between Feather and Key.

Put the objects in order, then mark the wrong slip. There’s only one arrangement that satisfies both tasks.

<details>
<summary>Hint</summary>

The last slip looks like a spacing constraint. Try setting it aside and see how much of the drawer you can reconstruct if the first five are all true.

</details>

<details>
<summary>Solution and check</summary>

**Button, Key, Whistle, Marble, Feather. Slip 6 is wrong.** There are two intervening drawers between the Key and Feather, not one.

If slips 1–5 are true, the Key is in drawer 2 or 4. It cannot be in drawer 4, because the Marble must be to its right but not at the end. So the Key and Whistle occupy 2 and 3. The Feather cannot be in 1 since it is to the right of the Whistle, so it is in 5. The Marble then goes in 4 and the Button in 1.

To rule out any other wrong slip, the checker fixes the adjacent Key/Whistle pair, then places the Marble and remaining two objects. Of the 24 arrangements meeting the remembered facts, none have zero wrong slips, exactly one has one wrong slip, and the other 23 have multiple wrong slips. The ranges are small enough to exhaust without guessing. Removing any one slip, and allowing at most one wrong slip among those left, leaves at least two arrangements.

</details>

Run `node verify.cjs` for the written case counts and `node build.cjs --check` to verify all 720 playable submissions. Desktop Chrome verified the full solution, keyboard selection, invalid input feedback, and reset. A spoken screen reader and phone weren’t tested.
