"""Exact move-graph audit for The Traveling Stamp; no solution paths are printed."""
from array import array
from collections import Counter, deque
from itertools import product
import json

from stamp import LEVELS, edges, stamps


def audit(size, goal, par):
    deck = list(stamps(size))
    follow = edges(deck)
    n = len(deck)
    length = (1 << (size * size)) * n

    def pack(ink, i):
        return ink * n + i

    def walk(queue, seen, reverse=False):
        while queue:
            state = queue.popleft()
            yield state
            ink, i = divmod(state, n)
            for j in follow[i]:
                # To reverse the latest press, remove i, not the prospective prior stamp j.
                flip = deck[i if reverse else j][0]
                nxt = pack(ink ^ flip, j)
                if seen[nxt] < 0:
                    seen[nxt] = seen[state] + 1
                    queue.append(nxt)

    first = [pack(mask, i) for i, (mask, axis, _) in enumerate(deck) if not axis]
    counts = []
    distinct = set()
    component_index = array('b', [-1]) * length
    components = array('i', [-1]) * length
    for seed in first:
        if components[seed] >= 0:
            continue
        components[seed] = 0
        # Each directed edge has a three-step return, so a forward component
        # cannot overlap an already enumerated component.
        count = 0
        for state in walk(deque([seed]), components):
            component_index[state] = len(counts)
            count += 1
            distinct.add(state // n)
        counts.append(count)

    # Independent membership recovery by reversing from every goal with a legal last stamp.
    reverse = array('i', [-1]) * length
    goals = [pack(goal, i) for i in range(n)]
    for g in goals:
        reverse[g] = 0
    for _ in walk(deque(goals), reverse, reverse=True):
        pass

    histogram = Counter()
    forward_goal_states = 0
    checked = 0
    checker = sum(1 << (r * size + c) for r in range(size) for c in range(size) if (r+c) % 2 == 0)
    indegree = Counter()
    for state, index in enumerate(component_index):
        if index < 0:
            continue
        checked += 1
        distance = reverse[state]
        histogram[distance] += 1
        ink, j = divmod(state, n)
        assert ink.bit_count() % 2 == 0
        assert deck[j][1] == 1 - (ink & checker).bit_count() % 2
        indegree[len(follow[j])] += 1
        if distance == 0:
            assert ink == goal
            forward_goal_states += 1
        if distance > 0:
            # Check the Bellman condition using only forward moves.
            children = [reverse[pack(ink ^ deck[k][0], k)] for k in follow[j]]
            assert distance == 1 + min(d for d in children if d >= 0)
        elif distance < 0:
            assert all(reverse[pack(ink ^ deck[k][0], k)] < 0 for k in follow[j])
    first_distances = [None if reverse[s] < 0 else reverse[s] + 1 for s in first]
    assert min(d for d in first_distances if d is not None) == par
    assert checked == sum(counts) == sum(histogram.values())
    parity_bound = (1 << (size * size - 1)) * size * (size - 1)
    assert checked <= parity_bound

    # Verify the three-press recovery directly, using set toggles and geometry.
    def cells(mask):
        return frozenset(divmod(i, size) for i in range(size * size) if mask & (1 << i))

    checked_edges = 0
    coordinate_deck = [(cells(mask), axis) for mask, axis, _ in deck]
    for (i, (a, ai)), (j, (b, bi)) in product(enumerate(coordinate_deck), repeat=2):
        allowed = ai != bi and len(a & b) == 1
        assert (j in follow[i]) == allowed
        if allowed:
            ink = cells(goal)
            after_edge = ink ^ b
            assert ((after_edge ^ a) ^ b) ^ a == ink
            checked_edges += 1

    return {
        "first_anchors_by_component": dict(Counter(component_index[s] for s in first)),
        "states_after_at_least_one_press": checked,
        "distinct_ink_pictures_after_first": len(distinct),
        "component_sizes": counts,
        "parity_upper_bound": parity_bound,
        "states_at_target": forward_goal_states,
        "stranded_states": histogram[-1],
        "max_presses_to_target_from_post_start_state": max(histogram),
        "presses_to_target_including_first_by_count": dict(Counter(str(d) if d is not None else 'stranded' for d in first_distances)),
        "remaining_press_histogram": dict(sorted(histogram.items())),
        "oriented_stamp_pairs_checked": checked_edges,
        "available_anchor_count_histogram": dict(sorted(indegree.items())),
    }


if __name__ == "__main__":
    results = {name: audit(*level) for name, level in LEVELS.items()}
    print(json.dumps(results, indent=2, sort_keys=True))
