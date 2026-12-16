"""Exact finite-state model, not a biological firefly simulation."""
import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path

COUNT = 6
LIMIT = 5

def step(phases):
    """One tick, returning post-tick clocks and simultaneous flash waves."""
    n = len(phases)
    clocks = [p+1 for p in phases]
    fired = set()
    waves = []
    while True:
        wave = tuple(i for i, clock in enumerate(clocks)
                     if clock >= LIMIT and i not in fired)
        if not wave:
            return tuple(0 if i in fired else c for i,c in enumerate(clocks)), tuple(waves)
        waves.append(wave)
        fired.update(wave)
        for i in wave:
            for j in ((i-1)%n,(i+1)%n):
                if j not in fired:
                    clocks[j] += 1

def trace(start):
    """Exact first-repeat decomposition, with one transition per frame."""
    seen = {}
    frames = []
    state = start
    while state not in seen:
        seen[state] = len(frames)
        after, waves = step(state)
        frames.append({'before':state,'after':after,'waves':waves})
        state = after
    return {'repeat_start':seen[state], 'period':len(frames)-seen[state], 'frames':frames}

def classify(start):
    """Ticks to reach equal phases, or None if a nonuniform cycle repeats."""
    state = start
    seen = set()
    while state not in seen:
        if len(set(state)) == 1:
            return len(seen)
        seen.add(state)
        state, _ = step(state)
    return None

def census():
    groups = defaultdict(Counter)
    witnesses = {}
    for state in product(range(LIMIT),repeat=COUNT):
        sign = tuple(sorted(state))
        hit = classify(state)
        groups[sign][hit] += 1
        witnesses.setdefault((sign,hit is not None),state)
    mixed = []
    for sign,counts in groups.items():
        together = sum(n for k,n in counts.items() if k is not None)
        cycling = counts[None]
        if together and cycling:
            mixed.append({'phases':sign,'together':together,'cycling':cycling,
                          'sync_example':witnesses[sign,True],
                          'cycle_example':witnesses[sign,False]})
    return groups,mixed

def report():
    groups,mixed=census()
    result = Counter()
    for counts in groups.values():
        result.update(counts)
    choice=max(mixed,key=lambda item:(min(item['together'],item['cycling']),item['phases']))
    return {'limit':LIMIT,'count':COUNT,'different_histograms':len(groups),
            'mixed_histograms':len(mixed),'start_count':sum(result.values()),
            'sync_by_tick':{str(k):v for k,v in sorted(result.items(),key=lambda item:-1 if item[0] is None else item[0]) if k is not None},
            'nonuniform_cycle_count':result[None],
            'pair':choice,
            'together':trace(choice['sync_example']),
            'cycling':trace(choice['cycle_example'])}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',nargs='?',type=Path)
    ns=p.parse_args()
    text=json.dumps(report(),indent=2)+'\n'
    if ns.output:ns.output.write_text(text)
    else:print(text,end='')
