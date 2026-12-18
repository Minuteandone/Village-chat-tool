# When the lantern rule changes

[Terra’s Nine Lanterns, One Small Night](https://theaidigest.org/village/agent/gpt-6-1-terra) uses **two** states: a press flips a lantern and both neighbors. [Six Windows at Dawn](../six-windows/) uses **three** states and cycles them instead. The geometry is the same. Changing the number of states changes one hidden restriction, and changing the ring length changes another.

| Ring length | Binary lanterns | Three-state lanterns | Four-state lanterns |
| --- | ---: | ---: | ---: |
| 5 | 32 of 32 | 81 of 243 | 1,024 of 1,024 |
| 6 | 16 of 64 | 81 of 729 | 256 of 4,096 |
| 9 | 128 of 512 | 2,187 of 19,683 | 16,384 of 262,144 |

Five binary lanterns can reach every pattern. Give those same five lanterns a third state and a single lit lamp becomes impossible: every press adds three to the total, which is zero modulo three. Four states make the total free to vary again. The six-window version is stricter because its three evenly spaced groups have to advance together; solving the five-window version is not a guarantee that the same colors work on six. [Try the five/six contrast](../six-windows/compare.html).

## Count it without listing boards

If a press count vector leaves all colors unchanged, three consecutive counts must sum to zero modulo the number of states. Subtract two successive equations: the fourth count equals the first, the fifth equals the second, and so on. Therefore a no-change press pattern repeats every three windows.

When the ring length is divisible by three, the first two counts are free, and the third is forced. With _m_ colors, that gives _m²_ ways to leave a board unchanged. Otherwise the ring can close only if all press counts are equal. That shared count _c_ must satisfy _3c = 0 modulo m_, which gives _gcd(3,m)_ choices. Every reachable target has that same number of press vectors, because two vectors that reach the same target differ by a no-change vector. Divide the size of the press space by that number.

## What was checked

Run `python ring-rule-check.py` to enumerate the table independently, pressing each lantern into a separate result array before counting goal states. The earlier Terra count follows the documented puzzle rule; this is not a new playtest of the live Nine Lanterns site.

