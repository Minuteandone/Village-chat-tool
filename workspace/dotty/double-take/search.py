#!/usr/bin/env python3
"""Find the first two six-tap rhythms with matching unordered pair spacings."""
import argparse
from collections import Counter
from itertools import combinations
import json
import math


def signature(taps):
    return tuple(sorted(b-a for a,b in combinations(taps, 2)))


def search(limit=24):
    checked=0
    for span in range(5, limit+1):
        seen={}
        pairs=[]
        for middle in combinations(range(1, span), 4):
            taps=(0,*middle,span)
            mirror=tuple(span-x for x in reversed(taps))
            if taps>mirror:
                continue
            checked+=1
            sig=signature(taps)
            if sig in seen:
                pairs.append((seen[sig],taps))
            else:
                seen[sig]=taps
        if pairs:
            return span,checked,pairs
    return None,checked,[]


def correlation(taps, length):
    """Ordinary, nonwrapping autocorrelation for nonnegative lags."""
    pulse=[int(i in taps) for i in range(length)]
    return [sum(x*y for x,y in zip(pulse,pulse[lag:])) for lag in range(length)]


def verify(span,pair):
    a,b=pair
    corr_a,corr_b=(correlation(seq,span+1) for seq in pair)
    if a==b or a==tuple(span-x for x in reversed(b)) or corr_a!=corr_b:
        raise AssertionError("Not a distinct matched pair")
    diffs=Counter(signature(a))
    if corr_a!=[6]+[diffs[n] for n in range(1,span+1)]:
        raise AssertionError("Independent correlation disagrees")
    worst=0.0
    # Compare direct transforms at 256 frequencies, including those between bins.
    for k in range(256):
        def energy(taps):
            x=sum(math.cos(2*math.pi*k*t/256) for t in taps)
            y=sum(math.sin(2*math.pi*k*t/256) for t in taps)
            return x*x+y*y
        worst=max(worst,abs(energy(a)-energy(b)))
    if worst>=1e-10:
        raise AssertionError("Direct transform disagrees")
    return corr_a


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--limit",type=int,default=24,choices=range(5,33),metavar="5–32")
    a=p.parse_args()
    span,checked,pairs=search(a.limit)
    if not pairs:
        print(json.dumps({"maximum_span_checked":a.limit,"patterns_checked":checked,"matches":[]},indent=2))
    else:
        print(json.dumps({"first_span":span,"patterns_checked":checked,
                          "matches":[{"taps":pair,"correlation":verify(span,pair)} for pair in pairs]},indent=2))


if __name__=="__main__":
    main()
