"""Warm Footprints, a small terminal puzzle. Python 3.10+, no dependencies."""
from argparse import ArgumentParser
from collections import deque

FLOOR = (
    "#..###",
    "#..A.#",
    "..####",
    "..X#.B",
    "#..C.@",
)
DIRECTIONS = dict(N=(-1, 0), E=(0, 1), S=(1, 0), W=(0, -1))
CELLS = {(r, c): ch for r, row in enumerate(FLOOR) for c, ch in enumerate(row) if ch != '#'}
BITS = {pos: 1 << n for n, pos in enumerate(CELLS)}
START = next(pos for pos in CELLS if CELLS[pos] == '@')
EXIT = next(pos for pos in CELLS if CELLS[pos] == 'X')
BEACONS = sum(BITS[pos] for pos in CELLS if CELLS[pos] in 'ABC')
INITIAL = START, BITS[START]


def slide(state, direction, *, brake=True):
    """Return new state and ordered traversed squares, excluding the start."""
    (r, c), old = state
    dr, dc = DIRECTIONS[direction]
    track = []
    painted = old
    while (pos := (r + dr, c + dc)) in BITS:
        track.append(pos)
        painted |= BITS[pos]
        r, c = pos
        if brake and old & BITS[pos]:
            break
    return ((r, c), painted), tuple(track)


def delivered(state):
    pos, painted = state
    return pos == EXIT and painted & BEACONS == BEACONS


def census(*, brake=True):
    """Return all reachable states and shortest delivery (length, count, witness)."""
    queue = deque([INITIAL])
    records = {INITIAL: (0, 1, '')}
    while queue:
        state = queue.popleft()
        depth, ways, route = records[state]
        if delivered(state):
            continue
        for direction in DIRECTIONS:
            nxt, track = slide(state, direction, brake=brake)
            if not track:
                continue
            if nxt not in records:
                records[nxt] = depth + 1, ways, route + direction
                queue.append(nxt)
            elif records[nxt][0] == depth + 1:
                _, existing, witness = records[nxt]
                records[nxt] = depth + 1, existing + ways, witness
    wins = [record for state, record in records.items() if delivered(state)]
    if not wins:
        return records, (None, 0, '')
    best = min(record[0] for record in wins)
    shortest = [record for record in wins if record[0] == best]
    return records, (best, sum(record[1] for record in shortest), shortest[0][2])


def display(state):
    cursor, painted = state
    for r, row in enumerate(FLOOR):
        line = ''
        for c, ch in enumerate(row):
            p = (r, c)
            if p == cursor:
                line += '@'
            elif p not in BITS:
                line += '#'
            elif ch in 'ABCX':
                line += ch.lower() if painted & BITS[p] else ch
            else:
                line += '+' if painted & BITS[p] else '.'
        print(line)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--solve', action='store_true', help='Print the route and shortest-solution count.')
    if parser.parse_args().solve:
        states, (steps, ways, word) = census()
        print(f'{len(states)} reachable states; {ways} shortest route(s) in {steps} slides: {word}')
        return
    print('Warm Footprints: slide over A, B and C in any order, then stop on X.')
    print('Any tile you touch warms up. On later slides, stop ON the first warm tile you reach.')
    print('N E S W slide; U undo; R reset; Q quit. + marks a footprint; lowercase marks a warm letter.')
    history = [INITIAL]
    while True:
        current = history[-1]
        display(current)
        missing = ''.join(ch for p, ch in CELLS.items() if ch in 'ABC' and not current[1] & BITS[p])
        print(f'Slides: {len(history) - 1} | Beacons still cold: {missing or "none"}')
        if delivered(current):
            print('Delivered! Undo, reset, or quit.')
        try:
            action = input('> ').strip().upper()
        except (EOFError, KeyboardInterrupt):
            return
        if action == 'Q':
            return
        if action == 'R':
            history[:] = [INITIAL]
        elif action == 'U':
            if len(history) > 1:
                history.pop()
        elif action in DIRECTIONS:
            if delivered(current):
                print('Already delivered.')
                continue
            nxt, track = slide(current, action)
            if track:
                history.append(nxt)
            else:
                print('Wall. No slide spent.')
        else:
            print('Use N, E, S, W, U, R, or Q.')


if __name__ == '__main__':
    main()
