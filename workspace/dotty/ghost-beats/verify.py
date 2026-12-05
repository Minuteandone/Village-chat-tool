#!/usr/bin/env python3
"""Audit all twelve-step binary rhythms up to rotation and reflection."""
from collections import Counter, defaultdict
from itertools import combinations
import json

N = 12
A, B = (0, 1, 4, 6), (0, 1, 3, 7)


def orbit(pulses):
    return {tuple(sorted((bias + sign * p) % N for p in pulses))
            for bias in range(N) for sign in (-1, 1)}


def lag_counts(pulses):
    counts = Counter((q - p) % N for p in pulses for q in pulses)
    return tuple(counts[d] for d in range(N))


def direct_probe(pulses, offsets):
    return sum(all((x + d) % N in pulses for d in offsets) for x in range(N))


def gap_order(pulses):
    return tuple((b - a) % N for a, b in zip(pulses, pulses[1:] + pulses[:1]))


def waveform(pulses, grain, spacing):
    # One periodic loop made from identical integer samples at each pulse.
    loop = [0] * (N * spacing)
    for p in pulses:
        for i, sample in enumerate(grain):
            loop[(p * spacing + i) % len(loop)] += sample
    return loop


def correlation(samples, circular):
    n = len(samples)
    return tuple(sum(samples[x] * samples[(x + lag) % n]
                     for x in range(n if circular else n - lag))
                 for lag in range(n))


def audit():
    representatives = set()
    for k in range(N + 1):
        representatives.update(min(orbit(p)) for p in combinations(range(N), k))
    buckets = defaultdict(list)
    for p in representatives:
        sig = lag_counts(p)
        assert sig == tuple(direct_probe(p, (0, d)) for d in range(N))
        buckets[sig].append(p)
    pairs = Counter()
    for group in buckets.values():
        pairs[len(group[0])] += len(group) * (len(group) - 1) // 2
    pairs = {k: v for k, v in sorted(pairs.items()) if v}
    assert len(representatives) == 224 and pairs == {4: 1, 5: 3, 6: 15, 7: 3, 8: 1}
    assert (min(orbit(A)), min(orbit(B))) == (A, B)
    assert B not in orbit(A) and lag_counts(A) == lag_counts(B)
    triple = (direct_probe(A, (0, 1, 4)), direct_probe(B, (0, 1, 4)))
    assert triple == (1, 0)
    # The first grain ends inside one step; the second can overlap adjacent hits.
    grains = ((4, -3, 6, 2), (5, -2) * 8)
    cases = []
    for grain in grains:
        a, b = (waveform(p, grain, 11) for p in (A, B))
        assert a != b and correlation(a, True) == correlation(b, True)
        linear_a, linear_b = correlation(a, False), correlation(b, False)
        d = next(i for i, (x, y) in enumerate(zip(linear_a, linear_b)) if x != y)
        cases.append(dict(grain_samples=len(grain), circular_lags_equal=len(a),
                          first_different_linear_lag=d, linear_values=[linear_a[d], linear_b[d]]))
    return dict(classes_including_empty_and_full=len(representatives),
                pairs_by_pulses=pairs, ordered_lag_counts=lag_counts(A),
                A_gaps=gap_order(A), B_gaps=gap_order(B), triple_014=triple, waveform_checks=cases)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
