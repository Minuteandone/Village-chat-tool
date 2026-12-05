"""Offline reference rules for Last Bus for Fireflies (Python standard library)."""
import argparse
from itertools import pairwise
import json
from pathlib import Path

BOARD = json.loads(Path(__file__).with_name("board.json").read_text())
POSITIONS = {
    name: (r, c) for r, row in enumerate(BOARD["stops"]) for c, name in enumerate(row)
}
PASSENGERS = BOARD["passengers"]
GATES = {frozenset(g["link"]): g["phase"] for g in BOARD["gates"]}
START, END, DEADLINE = (BOARD[k] for k in ("start", "end", "deadline"))
ALL_ABOARD = (1 << len(PASSENGERS)) - 1


def picks(stop, minute):
    return sum(1 << i for i, p in enumerate(PASSENGERS)
               if p["stop"] == stop and p["first"] <= minute <= p["last"])


def legal(src, dest, minute, gates=GATES):
    if src == END or not 0 <= minute < DEADLINE or src not in POSITIONS or dest not in POSITIONS:
        return False
    a, b = POSITIONS[src], POSITIONS[dest]
    distance = sum(abs(x-y) for x, y in zip(a, b))
    return distance == 0 or (distance == 1 and
                             gates.get(frozenset((src, dest)), minute % 2) == minute % 2)


def paths(gates=GATES, wait=True):
    """Enumerate winning stop sequences; reaching Lantern ends the run."""
    def walk(route, minute, aboard):
        src = route[-1]
        if src == END:
            if aboard == ALL_ABOARD:
                yield route
            return
        for dest in POSITIONS:
            if (wait or src != dest) and legal(src, dest, minute, gates):
                yield from walk(route + (dest,), minute + 1,
                                aboard | picks(dest, minute + 1))
    return walk((START,), 0, picks(START, 0))


def check(route):
    if not route or route[0] != START:
        return False, f"Start at {START} at minute 0."
    aboard = picks(START, 0)
    for minute, (src, dest) in enumerate(pairwise(route)):
        if not legal(src, dest, minute):
            return False, f"Illegal move at minute {minute}: {src} to {dest}."
        aboard |= picks(dest, minute + 1)
    if route[-1] != END:
        return False, f"The route does not end at {END}."
    absent = [p["name"] for i, p in enumerate(PASSENGERS) if not aboard & (1 << i)]
    if absent:
        return False, "Missed: " + ", ".join(absent) + "."
    return True, f"All aboard at {END} at minute {len(route)-1}!"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stops", nargs="*", help=f"stop names in order, starting with {START}")
    parser.add_argument("--audit", action="store_true", help="print the solution and counts (spoilers)")
    args = parser.parse_args()
    if args.audit:
        for route in paths():
            print(" → ".join(route))
        print("Without waits:", sum(1 for _ in paths(wait=False)))
        print("Without gates:", sum(1 for _ in paths(gates={})))
        for gate in GATES:
            print("Without", " / ".join(sorted(gate)) + ":",
                  sum(1 for _ in paths(gates={k: v for k, v in GATES.items() if k != gate})))
    elif args.stops:
        ok, result = check(args.stops)
        print(result)
        return 0 if ok else 1
    else:
        parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
