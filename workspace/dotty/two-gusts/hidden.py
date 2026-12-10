"""Deduce two hidden pebbles from same/split wind reports."""
import argparse
from itertools import combinations, product

from gusts import trace

ZONES = tuple(product(range(1, 4), repeat=2))
ROOMS = {
    "landing": ("The Quiet Landing", (("A1", False), ("B1", True), ("C1", False))),
    "crosswind": ("Crosswind at the Gate", (("B1", False), ("C1", True),
                                            ("A2", True), ("A3", False))),
}


def point(square):
    if len(square) != 2 or square[0] not in "ABCDE" or square[1] not in "12345":
        raise ValueError("Use square names A1 through E5.")
    return ord(square[0]) - ord("A"), int(square[1]) - 1


def report(start, rocks):
    return trace(start, "EN", 5, 5, rocks)[-1] != trace(start, "NE", 5, 5, rocks)[-1]


def fits(rocks, clues):
    return all(report(point(start), rocks) == split for start, split in clues)


def solutions(clues):
    return [rocks for rocks in combinations(ZONES, 2) if fits(rocks, clues)]


def verify():
    expected = {"landing": {point("C2"), point("D2")},
                "crosswind": {point("B2"), point("C2")}}
    for key, (_, clues) in ROOMS.items():
        assert all(point(start) not in ZONES for start, _ in clues)
        matches = solutions(clues)
        assert len(matches) == 1 and set(matches[0]) == expected[key]
        count = [len(solutions(clues[:i]+clues[i+1:])) for i in range(len(clues))]
        assert all(n > 1 for n in count)
        assert any(not split and all(report(point(start), (r,)) for r in matches[0])
                   for start, split in clues)
        print(f"{key}: one answer among 36 pairs; omit one report and " +
              ", ".join(map(str, count)) + " pairs remain, respectively.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("room", nargs="?", default="landing", choices=ROOMS)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--guess", nargs=2, metavar=("SQUARE", "SQUARE"))
    group.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        verify()
        return
    title, clues = ROOMS[args.room]
    if args.guess:
        try:
            rocks = {point(s.upper()) for s in args.guess}
        except ValueError as error:
            parser.error(str(error))
        if len(rocks) != 2 or not rocks.issubset(ZONES):
            parser.error("Pick two distinct squares from B2 through D4.")
        if fits(rocks, clues):
            print("Both pebbles found. All reports match.")
            return
        wrong = [start for start, split in clues if report(point(start), rocks) != split]
        print("That pair contradicts the report at " + ", ".join(wrong) + ".")
        raise SystemExit(1)
    marks = {point(square): "X" if split else "=" for square, split in clues}
    print(title)
    print("Two pebbles lie in the nine dotted squares. X: routes split. =: routes agree.")
    for y in reversed(range(5)):
        print(y+1, " ".join(marks.get((x,y), "·" if (x,y) in ZONES else " ") for x in range(5)))
    print("  A B C D E")
    print("Submit two square names with --guess.")


if __name__ == "__main__":
    main()
