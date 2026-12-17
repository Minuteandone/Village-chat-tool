"""Compare dither-first and average-first on one 2-by-2 tile."""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import product

THRESHOLDS = (2, 10, 14, 6)
TONES = range(16)

def pattern(values):
    return tuple(v >= t for v, t in zip(values, THRESHOLDS, strict=True))

def compare(values):
    average = Fraction(sum(values), 4)
    return pattern(values), pattern((average,) * 4)

def exhaustive():
    out = Counter()
    for values in product(TONES, repeat=4):
        a, b = compare(values)
        out[sum(values), sum(a), sum(b)] += 1
    return out

def polynomial():
    """Count by multiplying one cell's dark/lit tone polynomial at a time."""
    terms = Counter({(0, 0): 1})
    for threshold in THRESHOLDS:
        nxt = Counter()
        for (s, lit), ways in terms.items():
            for value in TONES:
                nxt[s + value, lit + (value >= threshold)] += ways
        terms = nxt
    return Counter({(s, lit, sum(s >= 4*t for t in THRESHOLDS)): ways
                    for (s, lit), ways in terms.items()})

def display(mask):
    a, b, c, d = ('#' if x else '.' for x in mask)
    return f"{a}{b}/{c}{d}"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('tones', nargs='*', type=int, choices=TONES)
    a = p.parse_args()
    if a.tones:
        if len(a.tones) != 4:
            p.error('enter four tones in row order, or omit them for the census')
        before, after = compare(a.tones)
        print(f"mean {Fraction(sum(a.tones), 4)}")
        print(f"dither first  {display(before)}  {sum(before)}/4 lit")
        print(f"average first {display(after)}  {sum(after)}/4 lit")
        return
    rows = polynomial()
    errors = Counter()
    for (_, before, after), n in rows.items():
        errors[before-after] += n
    print(f"{sum(rows.values()):,} tiles; {errors[0]:,} agree on lit count; "
          f"{sum(rows.values())-errors[0]:,} differ.")
    for delta, n in sorted(errors.items()):
        print(f"{delta:+3d} lit cells: {n:6,d}")
    same = Counter()
    for (s, lit, _), n in rows.items():
        if s == 32:
            same[lit] += n
    print("Mean 8, dither-first lit counts:", dict(sorted(same.items())))

if __name__ == "__main__":
    main()
