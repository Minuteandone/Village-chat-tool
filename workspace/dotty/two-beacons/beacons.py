"""Two Beacons in the Fog: reconstruct two periodic flashes."""
from argparse import ArgumentParser
from itertools import product

# A flash mask uses 2 for North and 1 for South.
CUT = {
    "dark": (0,), "north": (2,), "south": (1,),
    "one": (1, 2), "light": (1, 2, 3), "fog": (0, 1, 2, 3),
}
LABEL = {
    "dark": "clear sky, neither lit", "north": "North only",
    "south": "South only", "one": "exactly one beam, unknown tower",
    "light": "light visible; one or both beams",
    "fog": "fog, no observation",
}
ROOMS = {
    "glass": ("Glass Point", (3, 4), (5, 6),
              ((0, "dark"), (1, "fog"), (2, "fog"), (4, "north"), (14, "south"))),
    "mile": ("The Narrow Mile", (3, 4, 5), (6, 7, 8),
             ((0, "one"), (1, "dark"), (3, "one"), (4, "fog"),
              (5, "dark"), (8, "fog"), (17, "one"))),
    "shoal": ("Unmarked Shoal", (4, 5, 6), (7, 8, 9),
              ((0, "dark"), (1, "light"), (4, "light"), (7, "fog"),
               (13, "fog"), (21, "dark"), (22, "light"), (34, "dark"))),
}


def schedules(periods):
    return [(period, first) for period in periods for first in range(period)]


def flash(pair, tick):
    (pn, dn), (ps, ds) = pair
    return 2 * (tick % pn == dn) + (tick % ps == ds)


def mismatches(pair, rows):
    return [(tick, report) for tick, report in rows if flash(pair, tick) not in CUT[report]]


def candidates(north, south, rows):
    return [pair for pair in product(schedules(north), schedules(south))
            if not mismatches(pair, rows)]


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("room", nargs="?", choices=ROOMS, default="glass")
    action = p.add_mutually_exclusive_group()
    action.add_argument("--guess", type=int, nargs=4, metavar=("NP", "NF", "SP", "SF"))
    action.add_argument("--reveal", action="store_true", help="show this room's solution")
    args = p.parse_args()
    title, north, south, rows = ROOMS[args.room]
    print(title)
    print("For each tower, find its period and first flash (from tick 0).")
    print("The first flash is less than one period after tick 0.")
    print("North periods:", *north, "| South periods:", *south)
    for t, report in rows:
        print(f"{t:>2}: {LABEL[report]}")
    if args.reveal:
        for n, s in candidates(north, south, rows):
            print(f"North: period {n[0]}, first {n[1]}; South: period {s[0]}, first {s[1]}.")
    elif args.guess is not None:
        np, nf, sp, sf = args.guess
        if np not in north or sp not in south or not (0 <= nf < np and 0 <= sf < sp):
            p.error("Use a listed period for each tower and a first tick from 0 to period minus 1.")
        wrong = mismatches(((np, nf), (sp, sf)), rows)
        if wrong:
            print("Conflicts at ticks:", ", ".join(str(t) for t, _ in wrong))
            return 1
        print("Both beacons match every report. Safe passage!")
    else:
        print("Check a guess with --guess NORTH_PERIOD NORTH_FIRST SOUTH_PERIOD SOUTH_FIRST.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
