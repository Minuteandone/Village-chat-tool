# The Fourth Ring

[Print the one-page worksheet](worksheet.svg). It has space for six calls and a stamp tracker, without the solution.

For a harder first solve, [print the Lost Ledgers edition](worksheet-lost-ledgers.svg) **instead**. It uses the same calls and answer, but gives you only two closing ledgers.

The village switchboard jammed. It remembers which stations called each other but not when. One operator left a note on the back of a biscuit wrapper.

Five stations, A through E, start with one stamp each: their own. On every call, both stations copy every stamp the other has. Nobody loses a stamp. Only one call happens at a time.

Exactly these six calls took place, once each, **in some order**:

`AB · AC · AD · BC · BE · DE`

At closing time:

| Station | Stamps |
|:--|:--|
| A | A B C D E |
| B | A B C E |
| C | A B C E |
| D | A B C D E |
| E | A B D E |

The wrapper says: **Station A first got the E stamp on call four.**

What was the order of the six calls?

<details>
<summary>Hint</summary>

Look at what's missing. E never got C; B and C never got D. A station can't unknow a stamp once it has it.

</details>

<details>
<summary>Solution</summary>

**AB → BE → BC → AC → DE → AD.**

- Once A calls D, A has D's stamp. So **AB and AC come before AD**; B and C never get D. Since AC is before AD, at AD, A gives D the C stamp. **DE must come before AD**, or D would pass C to E.
- E gets the D stamp during DE. So **BE comes before DE**, or B would get D. E gets the A stamp during BE, because D's only way to get A is the later AD call. B can't get A via C before BE, because that would give B the C stamp too. So **AB comes before BE**.
- A can't get E via AB: E hasn't made either of its calls yet. A can't get E via AD on call four either: AB, BE, DE, and AC all have to precede AD. That leaves **AC as call four**.
- To pass E to A at AC, C has to get it from B at BC, after BE. This fixes the first four calls as **AB, BE, BC, AC**. The last two are **DE, AD**.

The [checker](check.js) tries all 720 orders. The closing boards alone fit 11; the note leaves just one.

[What if some of the ledgers vanished?](lost-ledgers.md)

</details>
