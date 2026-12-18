"""Six Windows at Dawn: the terminal board and its exact press census."""
from collections import Counter, deque
from itertools import product

DARK = (0,) * 6
CASES = {
    "twilight": (1, 2, 1, 2, 1, 2),
    "horizon": (1, 1, 1, 1, 1, 1),
    "blue-hour": (1, 0, 2, 1, 2, 0),
    "false-dawn": (1, 1, 1, 1, 1, 0),
}
PALETTE = ("dark", "amber", "white")


def turn(board, i):
    """Press a window and advance it and both neighbors."""
    if not 0 <= i < 6:
        raise ValueError("window must be 1–6")
    affected = {(i - 1) % 6, i, (i + 1) % 6}
    return tuple((value + (j in affected)) % 3 for j, value in enumerate(board))


def paint(taps):
    """Apply a press count at each window, independent of press order."""
    return tuple((taps[i - 1] + taps[i] + taps[(i + 1) % 6]) % 3 for i in range(6))


def bands(board):
    """Give the three opposing-pair sums, reduced modulo three."""
    return tuple((board[i] + board[i + 3]) % 3 for i in range(3))


def ways(board, target):
    delta = tuple((b - a) % 3 for a, b in zip(board, target, strict=True))
    return sorted((sum(taps), taps) for taps in product(range(3), repeat=6)
                  if paint(taps) == delta)


def survey():
    """Count reachable patterns by minimum number of individual presses."""
    distances = {DARK: 0}
    pending = deque([DARK])
    while pending:
        at = pending.popleft()
        for i in range(6):
            nxt = turn(at, i)
            if nxt not in distances:
                distances[nxt] = distances[at] + 1
                pending.append(nxt)
    return distances


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("card", choices=CASES, nargs="?", default="twilight")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--survey", action="store_true")
    mode.add_argument("--analyze", action="store_true")
    a = p.parse_args()
    if a.survey:
        counts = Counter(survey().values())
        print(f"Reachable: {sum(counts.values())} of {3**6}")
        for k, n in sorted(counts.items()):
            print(f"{k} press(es): {n} patterns")
        return
    goal = CASES[a.card]
    if a.analyze:
        options = ways(DARK, goal)
        if options:
            n = options[0][0]
            print(f"Minimum {n}; {sum(k == n for k, _ in options)} shortest press-count patterns")
        else:
            print("Unreachable; the opposing-pair sums do not change by equal amounts.")
        return

    at, past = DARK, []
    show = lambda board: " · ".join(f"{i}: {PALETTE[x]}" for i, x in enumerate(board, 1))
    print("Press 1–6 to cycle that window and both neighbors. 6 wraps to 1.")
    print("Commands: u undo, r reset, q quit. Press ! to claim a card is unreachable.")
    while True:
        print(f"Target  {show(goal)}\nNow     {show(at)}  ({len(past)} presses)")
        if at == goal:
            print(f"Matched in {len(past)} presses.")
            return
        try:
            key = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            return
        if key == "q":
            return
        if key == "!":
            if not ways(at, goal):
                print("Correct: this pattern cannot be reached.")
                return
            print("It can be reached. Keep looking.")
        elif key == "r":
            at, past = DARK, []
        elif key == "u" and past:
            at = past.pop()
        elif key in ("1", "2", "3", "4", "5", "6"):
            past.append(at)
            at = turn(at, int(key)-1)


if __name__ == "__main__":
    main()
