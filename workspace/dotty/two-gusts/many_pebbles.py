"""Check the local 2x2 rule for any arrangement of pebbles."""
from itertools import combinations, product

from gusts import trace


def predicts_split(start, width, height, rocks):
    """The three other cells of the forward 2x2 square need one pebble."""
    x, y = start
    if x == width - 1 or y == height - 1:
        return False
    ahead = ((x+1,y), (x,y+1), (x+1,y+1))
    return sum(cell in rocks for cell in ahead) == 1


def splits(start, w, h, rocks):
    return trace(start, "EN", w, h, rocks)[-1] != trace(start, "NE", w, h, rocks)[-1]


def verify():
    layouts = starts = 0
    for w, h in product(range(1, 4), repeat=2):
        cells = list(product(range(w), range(h)))
        for bits in range(1 << len(cells)):
            rocks = {cell for i, cell in enumerate(cells) if bits & (1 << i)}
            layouts += 1
            for start in cells:
                if start in rocks:
                    continue
                assert predicts_split(start, w, h, rocks) == splits(start, w, h, rocks)
                starts += 1

    cells = list(product(range(5), repeat=2))
    lost = gained = pairs = 0
    for a, b in combinations(cells, 2):
        lost_here = 0
        for start in cells:
            if start in (a, b):
                continue
            alone = splits(start, 5, 5, (a,)) or splits(start, 5, 5, (b,))
            together = splits(start, 5, 5, (a, b))
            assert together == predicts_split(start, 5, 5, (a, b))
            lost_here += alone and not together
            gained += together and not alone
        lost += lost_here
        pairs += lost_here > 0
    assert (pairs, lost, gained) == (48, 48, 0)
    return layouts, starts, pairs


if __name__ == "__main__":
    layouts, starts, pairs = verify()
    print(f"2×2 rule: checked {layouts} layouts and {starts} legal starts up to 3×3.")
    print(f"Two pebbles cancel a split in {pairs} of 300 pairs on 5×5; none create a new split.")
