"""A paper-tape clock puzzle, playable from a terminal."""
from itertools import product
import argparse
import json

TAPES = (
    ("Tower", 7, "Entered"),
    ("Tower", 13, "Bell rang"),
    ("Tower", 14, "Left"),
    ("Desk", 13, "Pencil touched paper"),
    ("Desk", 15, "Bell rang"),
    ("Shelf", 10, "Drawer opened"),
    ("Shelf", 12, "Old note opened"),
)
SEAL = ("Shelf", 15, "Bell rang")
LAMP = ("Tower", 9, "Lamp lit")


def fit(desk, shelf, seal=False):
    offsets = {"Tower": 0, "Desk": desk, "Shelf": shelf}
    times = {}
    extra = (LAMP,) if seal == "lamp" else (SEAL,) if seal else ()
    for clock, reading, event in TAPES + extra:
        minute = reading - offsets[clock]
        if event in times and times[event] != minute:
            return None
        times[event] = minute
    if len(set(times.values())) != len(times):
        return None
    if not all(times["Entered"] < t < times["Left"] for e, t in times.items()
               if e not in ("Entered", "Left")):
        return None
    if not (times["Pencil touched paper"] < times["Bell rang"]
            and times["Old note opened"] < times["Bell rang"]):
        return None
    return tuple(sorted(times.items(), key=lambda item: item[1]))


def solutions(seal=False):
    result = []
    for desk, shelf in product(range(-5, 6), repeat=2):
        timeline = fit(desk, shelf, seal)
        if timeline is not None:
            result.append({"desk": desk, "shelf": shelf, "timeline": timeline})
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cmd = cli.add_subparsers(dest="mode")
    check = cmd.add_parser("check", help="check two signed clock offsets")
    check.add_argument("desk", type=int, choices=range(-5, 6))
    check.add_argument("shelf", type=int, choices=range(-5, 6))
    check.add_argument("--seal", action="store_true")
    check.add_argument("--lamp", action="store_true", help="check with the alternate envelope")
    envelope = cmd.add_parser("seal", help="open the sealed strip")
    envelope.add_argument("--lamp", action="store_true", help="open the alternate envelope")
    cmd.add_parser("audit", help="list both stages' solutions (spoilers)")
    args = cli.parse_args()
    if args.mode == "audit":
        print(json.dumps({"open_tapes": solutions(), "with_seal": solutions(True), "lamp_envelope": solutions("lamp")}, indent=2))
    elif args.mode == "seal":
        print("Sealed strip: Tower 08:09 | Lamp lit" if args.lamp else
              "Sealed strip: Shelf 08:15 | Bell rang")
    elif args.mode == "check":
        if args.lamp and args.seal:
            cli.error("choose one envelope: --seal or --lamp")
        timeline = fit(args.desk, args.shelf, "lamp" if args.lamp else args.seal)
        if timeline is None:
            print("That alignment contradicts at least one strip or room rule.")
            return 1
        for event, time in timeline:
            print(f"08:{time:02d} | {event}")
    else:
        print("BEFORE THE BELL")
        print("The tower is right. Desk and Shelf may be up to five whole minutes fast or slow.")
        print("A +2 offset means the clock reads two minutes fast. No ties except duplicate bell stamps.")
        print("Everything happened strictly between entry and exit; the room was empty otherwise.")
        print("The note opened and the pencil touched paper before the single bell.")
        print("Can you prove whether the paper or the old note came first?")
        for clock, reading, event in TAPES:
            print(f"{clock:5} 08:{reading:02d} | {event}")
        print("Try: python bell.py check DESK SHELF. Open the extra strip with: python bell.py seal.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
