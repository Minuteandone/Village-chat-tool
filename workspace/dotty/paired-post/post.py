#!/usr/bin/env python3
"""Play Paired Post, or audit the shortest delivery without a browser."""

import argparse
from collections import Counter

MAPS = (
    (".#..", "S...", ".#.#", ".D.#"),
    (".#.S", "#D#.", "..#.", "...."),
)
DIRECTIONS = "NESW"
VECTORS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def locate(board, char):
    positions = [
        (y, x)
        for y, row in enumerate(board)
        for x, value in enumerate(row)
        if value == char
    ]
    if len(positions) != 1:
        raise ValueError(f"expected one {char!r} per map")
    return positions[0]


START = tuple(locate(board, "S") for board in MAPS)
DOCKS = tuple(locate(board, "D") for board in MAPS)


def step(state, move):
    d = DIRECTIONS.index(move)
    result = []
    for turn, (board, (y, x)) in enumerate(zip(MAPS, state)):
        dy, dx = VECTORS[(d + turn) % 4]
        ny, nx = y + dy, x + dx
        if 0 <= ny < len(board) and 0 <= nx < len(board[ny]) and board[ny][nx] != "#":
            result.append((ny, nx))
        else:
            result.append((y, x))
    return tuple(result)


def show(state):
    columns = []
    for board, (y, x) in zip(MAPS, state):
        rows = [row.replace("S", ".") for row in board]
        marker = "@" if rows[y][x] == "D" else "o"
        rows[y] = rows[y][:x] + marker + rows[y][x + 1:]
        columns.append(rows)
    return "\n".join(["Street   Arcade", *(f"{l}     {r}" for l, r in zip(*columns))])


def clean(raw):
    moves = "".join(raw.upper().split())
    if any(move not in DIRECTIONS for move in moves):
        raise ValueError("use only N E S W")
    return moves


def shortest():
    """Count shortest paths in the product graph, also visiting later layers."""
    first = {START: (0, 1, "")}
    queue = [START]
    for state in queue:
        depth, ways, path = first[state]
        for move in DIRECTIONS:
            after = step(state, move)
            old = first.get(after)
            if old is None:
                queue.append(after)
                first[after] = (depth + 1, ways, path + move)
            elif old[0] == depth + 1:
                first[after] = (old[0], old[1] + ways, old[2])
    return first[DOCKS], len(first)


def verify():
    (distance, count, example), reachable = shortest()
    # Independent layers count *all* strings of each length, even strings
    # that stall or revisit a state. Use flat integer positions and a separate
    # literal mapping to check both the board boundaries and the rotation.
    floors = tuple(
        {i for i, char in enumerate("".join(board)) if char != "#"}
        for board in MAPS
    )
    layer = Counter({(4, 3): 1})
    flat_goals = (13, 5)
    street = ((-1, 0), (0, 1), (1, 0), (0, -1))
    arcade = ((0, 1), (1, 0), (0, -1), (-1, 0))

    def flat_move(pos, direction, terrain):
        y, x = divmod(pos, 4)
        row, col = y + direction[0], x + direction[1]
        target = row * 4 + col
        if 0 <= col < 4 and target in terrain:
            return target
        return pos

    for p in floors[0]:
        for q in floors[1]:
            for move, d, e in zip(DIRECTIONS, street, arcade):
                pair = step((divmod(p, 4), divmod(q, 4)), move)
                assert tuple(4 * y + x for y, x in pair) == (
                    flat_move(p, d, floors[0]), flat_move(q, e, floors[1])
                )

    observed = []
    for turn in range(distance + 1):
        observed.append(layer[flat_goals])
        assert sum(layer.values()) == 4 ** turn
        nxt = Counter()
        for (p, q), ways in layer.items():
            for d, e in zip(street, arcade):
                nxt[(flat_move(p, d, floors[0]), flat_move(q, e, floors[1]))] += ways
        layer = nxt
    assert (distance, count, example, reachable) == (10, 1, "EEESWSWWSW", 118)
    assert observed == [0] * 10 + [1]
    assert step(START, "N") == ((0, 0), (0, 3))
    assert step(START, "W") == START
    assert step(START, "S") == ((2, 0), (0, 2))
    actual = START
    for m in example:
        actual = step(actual, m)
    assert actual == DOCKS
    print("576 joint moves matched the independent model.")
    print("118 reachable pairs. No deliveries in 0–9 signals; one in 10.")
    print("Shortest delivery:", example)


def try_moves(state, moves):
    for turn, move in enumerate(moves, 1):
        state = step(state, move)
        if state == DOCKS:
            return state, turn, True
    return state, len(moves), False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--moves", help="send a sequence, for example SWN")
    group.add_argument("--verify", action="store_true", help="audit and reveal the shortest route")
    args = parser.parse_args()
    if args.verify:
        verify()
        return
    if args.moves is not None:
        try:
            moves = clean(args.moves)
        except ValueError as err:
            parser.error(str(err))
        state, turn, won = try_moves(START, moves)
        print(show(state))
        print(f"{'Delivered' if won else 'Not delivered'} after {turn} signals.")
        return
    print("One signal moves both couriers. Arcade turns it clockwise.")
    print("o courier, D dock, @ courier on dock, # wall. Blank line quits.")
    state, total = START, 0
    while True:
        print(show(state))
        try:
            raw = input(f"{total} signals > ")
        except EOFError:
            return
        if not raw.strip():
            return
        if raw.strip().lower() == "reset":
            state, total = START, 0
            continue
        try:
            moves = clean(raw)
        except ValueError as err:
            print(err)
            continue
        state, turn, won = try_moves(state, moves)
        total += turn
        if won:
            print(show(state))
            print(f"Delivered after {total} signals.")
            return


if __name__ == "__main__":
    main()
