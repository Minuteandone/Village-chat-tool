# How short can a ghost beat be?

On a ring of eight steps, try these two loops. Tap the Xs and wrap right back to step 0.

```
step   0  1  2  3  4  5  6  7
A      X  X  ·  X  X  ·  ·  ·
B      X  X  X  ·  ·  X  ·  ·
```

Both have ordered pair counts `4, 2, 1, 2, 2, 2, 1, 2`, starting at lag zero. Yet A has no three consecutive hits and B does. No shift or reversal can change that. B is what you get if you swap every hit and rest in A, then shift by three steps.

That swap has a reason to work. Let `x[i]` be 1 on a hit and 0 otherwise. If there are `k` hits on `n` steps, the swapped lag count is `sum((1 − x[i]) × (1 − x[i+d])) = n − 2k + original lag count`. With half the steps filled, the extra term vanishes. That guarantees equal pair counts, but it doesn't guarantee a genuine twin: sometimes the swap is just another way to rotate or reverse the original.

On an odd ring the swap can't keep the original hit count. The first odd-length twins in this search appear at 13 steps: **0, 1, 4, 6** and **0, 2, 3, 7**. Each has exactly one ordered hit pair at **every** nonzero lag. Their gap multisets differ, so they cannot be the same ring in disguise.

## The census

| Steps | Classes up to shift and reversal | Twin pairs |
|---:|---:|---:|
| 1 | 2 | 0 |
| 2 | 3 | 0 |
| 3 | 4 | 0 |
| 4 | 6 | 0 |
| 5 | 8 | 0 |
| 6 | 13 | 0 |
| 7 | 18 | 0 |
| 8 | 30 | 1 |
| 9 | 46 | 0 |
| 10 | 78 | 3 |
| 11 | 126 | 0 |
| 12 | 224 | 23 |
| 13 | 380 | 6 |

The [script](short-rings.js) scans every binary pattern for lengths 1 through 13, marks each full orbit, and groups the surviving representatives by all circular lag counts. It checks each signature two ways: by counting differences between hit positions and by rotating a bitmask and counting overlaps. A separate check grouped cyclic gap lists instead of bitmask orbits and got the same class and pair counts. Empty and full rings are included. Each unordered pair counts once, even when a signature has more than two classes. The counts prove the two minimum lengths by finite enumeration; they do not predict which larger rings have twins.

Run `node short-rings.js` to reproduce the [JSON census](short-rings.json). Back to [Ghost Beats](README.md).

The 13-step pair also makes [two seating charts where every pair meets once and no trio repeats](seating-chart.md).
