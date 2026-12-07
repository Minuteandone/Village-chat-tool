"""Print the two shortest shared third-tap probes for the twelve-tick twins."""
from itertools import combinations

from grooves import double_matches, ring

FULL = (1 << 4) - 1


def motif_count(pattern, middle, edge):
    """Count placements facing either direction; a symmetric stencil counts once."""
    n = len(pattern)
    offsets = ((0, middle, edge),)
    if middle * 2 != edge:
        offsets += ((0, edge - middle, edge),)
    return sum(all(pattern[(start + d) % n] == "X" for d in shape)
               for shape in offsets for start in range(n))


def twins():
    groups = double_matches(12)
    assert len(groups) == 4 and all(len(v) == 2 for v in groups.values())
    return [tuple(map(ring, orders)) for orders in groups.values()]


def scan(pairs):
    report = {}
    for span in range(2, 12):
        for middle in range(1, span // 2 + 1):
            counts = tuple((motif_count(a, middle, span), motif_count(b, middle, span))
                           for a, b in pairs)
            mask = sum(1 << i for i, (a, b) in enumerate(counts) if a != b)
            report[middle, span] = counts, mask
    return report


def best_cover(report):
    """Minimize maximum span first, then number of stencils, then lexicographic order."""
    for cap in range(2, 12):
        pool = sorted(k for k in report if k[1] <= cap and report[k][1])
        union = 0
        for key in pool:
            union |= report[key][1]
        if union != FULL:
            continue
        for n in range(1, len(pool) + 1):
            for candidate in combinations(pool, n):
                covered = 0
                for key in candidate:
                    covered |= report[key][1]
                if covered == FULL:
                    return candidate
    return ()


def main():
    pairs = twins()
    report = scan(pairs)
    cover = best_cover(report)
    print("Minimum-width stencil set:", *(f"(0,{m},{s})" for m, s in cover))
    print("One stencil alone:", "possible" if any(mask == FULL for _, mask in report.values()) else "impossible")
    print("A             B             " + "   ".join(f"0,{m},{s}" for m, s in cover))
    for i, (a, b) in enumerate(pairs):
        counts = [" / ".join(map(str, report[k][0][i])) for k in cover]
        print(f"{a}  {b}  " + "   ".join(counts))
    for span in range(2, 6):
        first = [str(i + 1) for i in range(len(pairs))
                 if min((key[1] for key, (_, mask) in report.items() if mask & (1 << i)),
                        default=0) == span]
        if first:
            print(f"First distinguishable at span {span}: " + ", ".join(first))


if __name__ == "__main__":
    main()
