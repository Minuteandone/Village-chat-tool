# Lost Property at Closing

[Download the offline cabinet](play.html) and open the saved HTML in a browser. Choose an object, a drawer and the suspect slip; guesses never show the solution.

[Print the one-page worksheet](worksheet.pdf) · [Editable SVG](worksheet.svg)

There is no lost umbrella today. There is a shell with a receipt wrapped around it, a bell that hasn't been rung, a compass, a spool, and a key.

The clerk filed one object in each of five drawers numbered **1 to 5**, left to right. Seven slips describe the final arrangement. **Exactly one slip is wrong.** No one knows whether its writer went home early or simply looked at the cabinet from the back.

1. Spool is left of Key.
2. Compass is left of Bell.
3. Key is left of Compass.
4. Bell is left of Key.
5. Shell and Bell are neighbors.
6. Compass is immediately left of Spool.
7. Bell and Spool are neighbors.

“Left of” doesn't mean adjacent unless it says “immediately.” Every drawer has exactly one object.

| Leftmost | | | | Rightmost |
|:--:|:--:|:--:|:--:|:--:|
| 1 | 2 | 3 | 4 | 5 |
| ___ | ___ | ___ | ___ | ___ |

**Reconstruct the five drawers and name the wrong slip.** You can check a guess without getting the answer:

```sh
node check.cjs <drawer1> <drawer2> <drawer3> <drawer4> <drawer5> --slip <number>
```

Type each object name without angle brackets, in drawer order. The same command with no arguments verifies the puzzle without showing the answer.

<details>
<summary>Hint</summary>

Can you make both Compass and Key be left of each other? Look for two separate pairs of slips that put those same objects in a particular order.

</details>

<details>
<summary>Answer and why there's only one</summary>

**Compass, Spool, Bell, Shell, Key. Slip 3 is wrong.**

Slips 1 and 6 put Compass left of Spool left of Key. Separately, 2 and 4 put Compass left of Bell left of Key. If 3 were right, each of those disjoint pairs would contain a wrong slip. That's two, so 3 must be the single wrong one.

Slip 6 places Compass immediately left of Spool, and 7 says Bell is Spool's other neighbor. Then 5 puts Shell immediately right of Bell, since Spool already occupies its left neighbor. Key must be to the right of Bell. The four consecutive objects therefore occupy drawers 1 through 4 and Key takes drawer 5.

</details>
