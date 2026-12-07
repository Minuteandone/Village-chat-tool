"""Find pulse rings that have equal gap inventories but different grooves."""
import argparse
from collections import defaultdict

MAX_STEPS = 16


def canonical_gaps(gaps):
    """Forget both the starting hit and the direction around the ring."""
    return min(
        direction[i:] + direction[:i]
        for direction in (gaps, gaps[::-1])
        for i in range(len(gaps))
    )


def collisions(steps):
    """Return {sorted gap tuple: distinct cyclic orders}, excluding singletons."""
    if not 1 <= steps <= MAX_STEPS:
        raise ValueError(f"steps must be in 1..{MAX_STEPS}")
    groups = defaultdict(set)
    # Every nonempty rotational class has a representative with a hit at zero.
    for mask in range(1, 1 << steps, 2):
        hits = [i for i in range(steps) if mask & (1 << i)]
        gaps = tuple(b - a for a, b in zip(hits, hits[1:] + [steps]))
        groups[tuple(sorted(gaps))].add(canonical_gaps(gaps))
    return {k: tuple(sorted(v)) for k, v in sorted(groups.items()) if len(v) > 1}


def ring(gaps):
    cells = ["."] * sum(gaps)
    tick = 0
    for gap in gaps:
        cells[tick] = "X"
        tick += gap
    return "".join(cells)


def pair_counts(pattern):
    """Count all ordered hit pairs at every ring offset, including zero."""
    n = len(pattern)
    return tuple(sum(pattern[i] == pattern[(i + d) % n] == "X" for i in range(n))
                 for d in range(n))


def double_matches(steps):
    """Return groups with both equal gap inventories and equal pair counts."""
    out = {}
    for inventory, orders in collisions(steps).items():
        groups = defaultdict(list)
        for order in orders:
            groups[pair_counts(ring(order))].append(order)
        for counts, matches in sorted(groups.items()):
            if len(matches) > 1:
                out[inventory, counts] = tuple(matches)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("steps", type=int, help=f"ring size, 1–{MAX_STEPS}")
    parser.add_argument("--both", action="store_true", help="also require equal pair counts")
    parser.add_argument("--all", action="store_true", help="print every collision group")
    args = parser.parse_args()
    if not 1 <= args.steps <= MAX_STEPS:
        parser.error(f"steps must be in 1..{MAX_STEPS}")
    if args.both:
        groups = double_matches(args.steps)
        print(f"{args.steps} ticks: {len(groups)} groups match both measures")
    else:
        groups = {(gaps, None): variants for gaps, variants in collisions(args.steps).items()}
        print(f"{args.steps} ticks: {len(groups)} ambiguous gap inventories")
    examples = list(groups.items())
    for (gaps, counts), variants in examples if args.all else examples[:1]:
        print("Gaps:", *gaps)
        if counts is not None:
            print("Pairs by offset:", *counts)
        for order in variants:
            print(" ", ring(order), " order:", *order)


if __name__ == "__main__":
    main()
