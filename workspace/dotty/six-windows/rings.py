"""Solve any circular three-state window puzzle with at most nine seed pairs."""
from itertools import product


def apply(taps):
    return tuple((taps[i-1] + v + taps[(i+1)%len(taps)]) % 3
                 for i, v in enumerate(taps))


def solve(target, start=None):
    """Return reduced press vectors sorted by press count, then lexically."""
    target = tuple(target)
    n = len(target)
    start = (0,) * n if start is None else tuple(start)
    if n < 3 or len(start) != n or any(v not in (0, 1, 2) for v in start + target):
        raise ValueError("start and goal must have the same length (at least 3), with digits 0–2")
    d = [(y-x)%3 for x, y in zip(start, target)]
    out = []
    for a, b in product(range(3), repeat=2):
        taps = [a, b]
        for i in range(1, n-1):
            taps.append((d[i] - taps[i] - taps[i-1])%3)
        if (taps[-1]+a+b)%3 == d[0] and (taps[-2]+taps[-1]+a)%3 == d[-1]:
            out.append(tuple(taps))
    return sorted(out, key=lambda t: (sum(t), t))


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("goal", help="e.g. 121212 (dark=0, amber=1, white=2)")
    p.add_argument("--start", help="optional initial colors; default: all dark")
    a = p.parse_args()
    try:
        goal = tuple(map(int, a.goal))
        start = None if a.start is None else tuple(map(int, a.start))
        r = solve(goal, start)
    except ValueError as exc:
        p.error(str(exc))
    if not r:
        d = tuple((y-x)%3 for x,y in zip(start or (0,)*len(goal), goal))
        if len(d)%3:
            print(f"Impossible: the total color change is {sum(d)%3} mod 3, not zero.")
        else:
            totals = [sum(d[i::3])%3 for i in range(3)]
            print(f"Impossible: the three stripe changes are {totals}, not all equal.")
        return
    n = sum(r[0])
    print(f"Minimum: {n} presses; {sum(sum(v)==n for v in r)} shortest press-count pattern(s).")
    print("Presses per window (clockwise):", "".join(map(str,r[0])))
    print(f"{len(r)} patterns if every window can be pressed 0, 1 or 2 times.")
    print("Order doesn't matter.")


if __name__ == "__main__":
    main()
