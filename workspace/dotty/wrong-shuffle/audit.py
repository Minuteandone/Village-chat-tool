"""Verify the one-swap census with position cycles and literal repeated deals."""
from collections import Counter
from itertools import combinations
from math import lcm

N = 52
DECK = list(range(N))


def riffle(deck):
    """Alternate from two physical piles, then return the dealt order."""
    dealt = []
    for left, right in zip(deck[:N//2], deck[N//2:]):
        dealt.extend((left, right))
    return dealt


def cycle_lengths(pair=None):
    # Map each old slot to its new slot, not new slots to old cards.
    move = [2*i + int(i >= N//2) - N*int(i >= N//2) for i in range(N)]
    if pair is not None:
        a, b = pair
        move = [b if i == a else a if i == b else i for i in move]
    assert sorted(move) == DECK
    seen = set()
    lengths = []
    for i in DECK:
        if i in seen:
            continue
        size, j = 0, i
        while j not in seen:
            seen.add(j)
            size += 1
            j = move[j]
        assert j == i
        lengths.append(size)
    return sorted(lengths)


def literal_return(pair, bound=120):
    deck = DECK
    for tick in range(1, bound + 1):
        deck = riffle(deck)
        if pair is not None:
            a, b = pair
            deck[a], deck[b] = deck[b], deck[a]
        if deck == DECK:
            return tick
    raise AssertionError(f"No return within {bound} for {pair}")


def main():
    assert cycle_lengths() == [1, 1, 2, 8, 8, 8, 8, 8, 8]
    assert literal_return(None) == 8
    assert cycle_lengths((22, 23)) == [1, 1, 2, 3, 5, 8, 8, 8, 8, 8]
    state = DECK
    for step in range(1, 121):
        state = riffle(state)
        state[22], state[23] = state[23], state[22]
        if step == 40:
            assert [i+1 for i, card in enumerate(state) if card != i] == [23, 38, 45]
    assert state == DECK
    adjacent, any_pair = Counter(), Counter()
    slow = []
    for a, b in combinations(DECK, 2):
        pair = a, b
        count = lcm(*cycle_lengths(pair))
        assert count == literal_return(pair), pair
        any_pair[count] += 1
        if b == a + 1:
            adjacent[count] += 1
            if count == 120:
                slow.append((a + 1, b + 1))

    assert any_pair == {8: 26, 16: 960, 24: 52, 40: 96, 56: 48, 72: 96, 120: 48}
    assert adjacent == {16: 41, 40: 4, 56: 2, 72: 2, 120: 2}
    assert slow == [(23, 24), (29, 30)]
    print("Return | Adjacent pairs | All pairs")
    for count in sorted(any_pair):
        print(f"{count:6} | {adjacent[count]:14} | {any_pair[count]:9}")
    print("120-shuffle adjacent pairs:", slow)


if __name__ == "__main__":
    main()
