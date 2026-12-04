"""Exhaustively verify the four-cue puzzle; prints spoilers."""
from itertools import product

LAMPS = (0b00011, 0b00110, 0b01100, 0b11000, 0b10001)
CUES = (0b00101, 0b00110, 0b01010, 0b11110)


def move(state, switch_mask):
    """Apply a set of switch flips to the current lamp mask."""
    for i, change in enumerate(LAMPS):
        if switch_mask >> i & 1:
            state ^= change
    return state


def plans(apply_cooldown):
    """Search all 32 masks at every reachable stage, starting from all off."""
    def visit(i, state, previous, selected):
        if i == len(CUES):
            yield selected
            return
        for switch_mask in range(32):
            if apply_cooldown and previous & switch_mask:
                continue
            if move(state, switch_mask) == CUES[i]:
                yield from visit(i+1, CUES[i], switch_mask, selected+(switch_mask,))
    return list(visit(0,0,0,()))


def describe(mask):
    return "".join(ch for i,ch in enumerate("ABCDE") if mask>>i&1)


def size(seq):
    return sum(bin(m).count("1") for m in seq)


if __name__ == "__main__":
    options = plans(False)
    legal = plans(True)
    assert len(options) == 16 and legal == [(28, 1, 4, 19)]
    assert size(legal[0]) == 8 and min(map(size,options)) == 6
    # Cross-check using a separate per-lamp parity calculation.
    digits = [[1,2],[2,3],[3,4],[4,5],[5,1]]
    masks = list(product([0,1],repeat=5))
    states = [set(),{1,3},{2,3},{2,4},{2,3,4,5}]
    allowed = []
    for before,after in zip(states,states[1:]):
        allowed.append([
            {i for i,use in enumerate(bits) if use}
            for bits in masks
            if {lamp for lamp in range(1,6)
                if sum(use and lamp in digits[i] for i,use in enumerate(bits))%2} == before^after
        ])
    again = [tuple(sum(1<<i for i in s) for s in seq) for seq in product(*allowed)
             if all(not(a&b) for a,b in zip(seq,seq[1:]))]
    assert again == legal and list(map(len,allowed)) == [2]*4
    print("16 matching plans ignore cooldown; 1 follows it.")
    print("Unique plan:", " / ".join(map(describe,legal[0])), "(8 moves; no-cooldown minimum 6).")
