# Seven Bells After Midnight

[Download the offline instrument](play.html) and open the saved HTML in a browser. Step through the relay or press **Play**. It starts silent; turn on **Sound** to hear the bells, or use **Find the repeat** to skip straight to the first full repeat. The board rebuilds with `node render.cjs > play.html`.

[Two Ropes, One Run](music/) is a short recording of two starts converging.

The bell keeper has gone home. Bell A rings once, pulls a cord, and the next bell takes over. Each bell has two cords and remembers which one it will pull next. After ringing, it flips **only its own** switch.

| Bell | Cord 0 | Cord 1 |
|:--:|:--:|:--:|
| A | B | D |
| B | C | E |
| C | D | A |
| D | E | F |
| E | F | A |
| F | G | C |
| G | A | B |

Start with A ready and all seven switches at 0. The first few bells are **A B C D E F G A D F C A**. The two rings of A don't pull the same cord. Can you tell when the whole mechanism, including all seven switches, first repeats?

To ring it yourself, no packages needed:

```sh
node relay.cjs walk A 0000000 20
node relay.cjs census
```

The digits are the displayed switch positions for A through G, in that order. The walk lists the bells that ring, starting with the bell you selected.

<details>
<summary>What the full census found</summary>

All **896** settings (seven possible first bells × 128 switch combinations) lead to the **same 490-ring cycle**. Nearly half start outside the cycle. None take more than five rings to enter it.

| Rings before reaching the cycle | 0 | 1 | 2 | 3 | 4 | 5 |
|:--|--:|--:|--:|--:|--:|--:|
| Starting settings | 490 | 220 | 124 | 40 | 18 | 4 |

One complete cycle rings A 90 times, B 64, C 70, D 80, E 72, F 76 and G 38. This is a count of rings, not necessarily an even beat.

</details>

<details>
<summary>Why one cycle, and why 490?</summary>

Each bell must ring an even number of times in a cycle to restore its own switch. If it rings twice, it sends one ring to each of its neighbors. Let lowercase a through g count the number of times **each cord** of that bell is pulled. The next rings arriving at a bell must account for all its rings. This gives:

```text
2a = c + e + g
2b = a + g
2c = b + f
2d = a + c
2e = b + d
2f = d + e
2g = f
```

For example, using f = 2g and replacing a by 2b − g gives c = b/2 + g, then d = 5b/4 and e = 9b/8. Now 4g = d + e = 19b/8, so b = 32g/19. Substituting back, the smallest positive integer cord totals are **45, 32, 35, 40, 36, 38, 19**. Every cycle length is a positive multiple of twice their sum, 490.

There are only 896 possible states, so two disjoint cycles would need more states than exist. Some cycle must exist, and one cannot be 980 rings long. That leaves exactly one cycle of length 490. The checker also finds it directly and counts how far all other states are from it.

</details>
