"""Find a shortest Rain in the Lift route conditioned on the first catch."""
from collections import deque
import json
from puzzle import DATA, DIRECTIONS, Room

def first_catch(room, state):
    caught = ''.join(c for c, p, g in zip('AB', state, room.goal) if p == g)
    return caught or None

def scan_orders(room):
    start = (room.start, None)
    q = deque([start])
    routes, counts = {start: ''}, {start: 1}
    while q:
        current = q.popleft()
        state, order = current
        for direction in DIRECTIONS:
            nxt = room.step(state, direction)
            if nxt == state:
                continue
            key = nxt, order or first_catch(room, nxt)
            route = routes[current] + direction
            if key not in routes:
                routes[key], counts[key] = route, 0
                q.append(key)
            if len(routes[key]) == len(route):
                counts[key] += counts[current]
    return {order: (routes[key], counts[key]) for order in ('A', 'B', 'AB')
            if (key := (room.goal, order)) in routes}

if __name__ == '__main__':
    for name, rows in json.loads(DATA.read_text()).items():
        print(name, scan_orders(Room(tuple(rows))))
