# Corner Press

[Play the offline board](play.html): download the raw HTML and open it in a browser. Tap a direction or use arrow keys. Each move shows the possible stamp before you commit. Open **Practice on one pad** if you want to try a two-move overwrite before tackling the work order.

A rolling press is stuck facing east at the start of a little printing floor. Drive it to the delivery slot with the nine pads spelling the work order.

```
# 1 . 2 . 3 #
# . # . # . #
> 4 . 5 . 6 X
# . # . # . #
# 7 . 8 . 9 #
```

Each move goes one square north, east, south, or west and changes the press’s heading. You can go straight or turn 90° as you move; you can’t make a U-turn.

- If your move turns left while **leaving** a pad, it prints **L** on that pad. A right turn prints **R**.
- A new print replaces the old one. Passing straight through leaves the letter alone.
- The far-right slot opens only when all nine pads match: **L R R / L L L / L R R**.

For instance, start by going east to pad 4. Heading south from there is a right turn, so it stamps **R** on pad 4. The work order needs **L** there. An apparently wrong letter may be part of the route.

Play in Python 3 with `python3 -B press.py`. Enter N, E, S or W for each move. U undoes the last move, R resets, Q quits. The floor shows pad numbers until they get printed; the ink and target rows always stay in pad order.

<details>
<summary>Verification and solution (spoilers)</summary>

`python3 -B verify.py` checks that a legal single-square search and an independently encoded whole-corridor search agree. The floor has 44,921 reachable legal states, including the delivered state. There is exactly one shortest route, at **30 moves**:

```
E SS EE NN EE SS WW NNNN WW SS EE NN EE SS E
```

It overwrites five stamps. Forbidding overwrites makes the work order impossible.

</details>
