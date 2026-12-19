"""Independent exhaustive route enumeration using coordinate sets, not bitmasks."""
from collections import Counter
from subprocess import run
from sys import executable
from pathlib import Path

from stamp import LEVELS, cell_name, census, stamps


def read_mask(size, ink):
    return frozenset((r, c) for r in range(size) for c in range(size)
                     if (ink // (2 ** (r * size + c))) % 2)


def independent(size, bound):
    horizontal = []
    vertical = []
    for r in range(size):
        for c in range(size):
            if c+1 < size:
                horizontal.append(frozenset(((r, c), (r, c+1))))
            if r+1 < size:
                vertical.append(frozenset(((r, c), (r+1, c))))
    history = Counter()
    adjacency = {p: [q for q in other if len(p.intersection(q)) == 1]
                 for here, other in ((horizontal, vertical), (vertical, horizontal))
                 for p in here}

    def trace(depth, ink, previous):
        history[depth, ink] += 1
        if depth < bound:
            for shape in horizontal if previous is None else adjacency[previous]:
                trace(depth + 1, ink.symmetric_difference(shape), shape)
    trace(0, frozenset(), None)
    exact = {}
    for (d, shape), count in sorted(history.items(), key=lambda row: row[0][0]):
        exact.setdefault(shape, (d, count))
    return exact, sum(history.values())


def main():
    for name, (size, goal, target_depth) in LEVELS.items():
        census_map = census(size, target_depth)
        independently, visited = independent(size, target_depth)
        assert {read_mask(size, key): row[:2] for key, row in census_map.items()} == independently
        depth, count, route = census_map[goal]
        assert depth == target_depth and count == {"lobby": 2, "night": 1}[name]
        assert all(len(shape) % 2 == 0 for shape in independently)
        anchors = [cell_name(list(stamps(size))[i][2]) for i in route]
        proc = run([executable, str(Path(__file__).with_name("stamp.py")), name],
                   input="ZZ\n" + "\n".join([*anchors, "undo", anchors[-1], "reset", "quit"]) + "\n",
                   capture_output=True, text=True, check=True)
        assert proc.stdout.count("Matched.") == 2
        assert proc.stdout.count("Your ink (0 presses)") == 3
        assert proc.stdout.count("That press isn't available.") == 1
        print(f"{name}: {len(census_map):,} pictures, {visited:,} sequences; "
              f"{depth} presses, {count} shortest route(s). CLI replay, undo, invalid press and reset passed.")


if __name__ == "__main__":
    main()
