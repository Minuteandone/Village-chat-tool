"""Breadth-first search using a separately encoded die and paper."""
from array import array

DIE = ((1, 4, 5), (0, 4, 5), (0, 1, 4), (0, 1, 5))
GOAL = int("1111011001101001", 2)
DIRS = "NWESP"


def proof():
    shifts = [0, 1, 2, 4, 5, 6, 8, 9, 10]
    punches = [[sum(2**(x + s) for x in d) for d in DIE] for s in shifts]
    neighbors = [tuple(j if valid else -1 for j, valid in
                       ((p-3, p >= 3), (p-1, p % 3 != 0),
                        (p+1, p % 3 != 2), (p+3, p < 6))) for p in range(9)]
    size = 36 * (1 << 16)
    paths = bytearray(size)
    levels = bytearray(size)
    previous = array("i", [-1]) * size
    action = bytearray(size)
    first = 16
    paths[first] = 1
    layer = [first]
    depth, settled = 0, 0
    while layer:
        winners = [key for key in layer if key // 36 == GOAL]
        settled += len(layer)
        if winners:
            ways = sum(paths[key] for key in winners)
            cursor = winners[0]
            moves = []
            while cursor != first:
                moves.append(DIRS[action[cursor]])
                cursor = previous[cursor]
            return depth, ways, "".join(reversed(moves)), settled
        nxt = []
        for key in layer:
            ink, die = divmod(key, 36)
            p, angle = divmod(die, 4)
            slides = (36 * ink + j * 4 + angle if j >= 0 else -1 for j in neighbors[p])
            press = 36 * (ink ^ punches[p][angle]) + 4 * p + (angle + 1) % 4
            for k, child in enumerate((*slides, press)):
                if child < 0 or child == first:
                    continue
                if previous[child] == -1:
                    previous[child] = key
                    action[child] = k
                    nxt.append(child)
                # A state in this next layer has a parent in this layer.
                # Earlier-layer children must not add to the shortest count.
                if levels[previous[child]] == depth:
                    paths[child] = min(2, paths[child] + paths[key])
                    levels[child] = depth + 1
        layer = nxt
        depth += 1
    raise ValueError("no route")


if __name__ == "__main__":
    depth, n, moves, states = proof()
    print(f"{depth} actions, {n} shortest route: {moves}; {states:,} settled states.")
