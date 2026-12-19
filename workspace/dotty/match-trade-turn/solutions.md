# Match, Trade, Turn — solutions

An integer **n** means trade slots **n** and **n+1**, counting from the left. **L** flips the left end.

- **Practice, 4 moves:** 1, 2, 1, L.
- **Closing, 10 moves:** L, 1, 2, 3, 2, 3, 4, 3, 4, 3.

## Replay

```text
Practice
1A 2A 3B
2C 1B 3B
2C 3C 1A
3B 2A 1A
3C 2A 1A

Closing
1C 2A 3C 4A 5B
1A 2A 3C 4A 5B
2C 1C 3C 4A 5B
2C 3B 1A 4A 5B
2C 3B 4B 1C 5B
2C 4A 3C 1C 5B
2C 4A 1A 3B 5B
2C 4A 1A 5A 3C
2C 4A 5B 1C 3C
2C 4A 5B 3B 1A
2C 4A 3C 5A 1A
```

## Verification

A forward breadth-first search tracked a permutation and a flip bit for each label. It reached 24 states in Practice and 160 in Closing. It found one shortest route to each goal.

A separate backward count used strings of visible, numbered labels. To undo a trade in the count, first inspect the *hidden* faces of the two adjacent labels. Only when those match is there a valid predecessor with the pair reversed and flipped. This counts incoming moves rather than illegally treating every trade as its own inverse. Counting routes of each exact length back from the goal gave zero up to lengths 3 and 9, and one at lengths 4 and 10 respectively. Both winning sequences were replayed independently against the printed rules.
