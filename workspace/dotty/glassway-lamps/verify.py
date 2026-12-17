"""Independent backward search using coordinates and a set of individual lit lamps."""
from collections import deque
from glassway import HALLS, census, solve

EXPECTED = {"practice": (5, 1), "gallery": (17, 1)}


def backwards(hall):
    h, w = len(hall.layout), len(hall.layout[0])
    tiles = {(r,c): v for r,row in enumerate(hall.layout) for c,v in enumerate(row)}
    floor = {pos for pos,v in tiles.items() if v != "G"}
    start = next(pos for pos,v in tiles.items() if v == "S")
    exit_ = next(pos for pos,v in tiles.items() if v == "E")
    pairs = [(divmod(i, w), divmod(h*w-1-i, w)) for i in range(h*w//2)]
    start_lights = frozenset(p for i, pair in enumerate(pairs) if hall.initial_lights >> i & 1
                             for p in pair)
    goal = (start, start_lights)
    root = (exit_, frozenset())
    todo = deque([root])
    distance, ways = {root: 0}, {root: 1}
    while todo:
        current = todo.popleft()
        (r,c), lit = current
        # Reverse a forward arrival: toggle the current tile, not the predecessor.
        former_lamps = lit.symmetric_difference(((r,c),(h-1-r,w-1-c)))
        for p in ((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
            if p not in floor:
                continue
            previous = (p, former_lamps)
            if previous not in distance:
                todo.append(previous)
                distance[previous], ways[previous] = distance[current]+1, 0
            if distance[previous] == distance[current]+1:
                ways[previous] += ways[current]
    return distance[goal], ways[goal], len(distance)


def check_moves(hall):
    graph, _, _, edges = census(hall)
    width = hall.width
    n = len(hall.tiles)
    for tile, mask in graph:
        r,c = divmod(tile, width)
        lit = {i for i in range(n) if (mask >> min(i,n-1-i)) & 1}
        for action,(dr,dc) in zip("NESW",((-1,0),(0,1),(1,0),(0,-1))):
            x,y = r+dr,c+dc
            got = hall.step((tile,mask), action)
            dest = x*width+y
            if x<0 or y<0 or x>=len(hall.layout) or y>=width or hall.layout[x][y]=="G":
                assert got is None
            else:
                flipped = lit ^ {dest,n-1-dest}
                assert got == (dest,sum(1 << i for i in flipped if i<n//2))
    return len(graph), edges


for name,hall in HALLS.items():
    route,count,states,edges = solve(hall)
    assert (len(route),count) == EXPECTED[name]
    assert (len(route),count,states) == backwards(hall)
    assert (states,edges) == check_moves(hall)
    print(f"{name}: {len(route)} steps, {count} shortest route; "
          f"{states} states, {edges} legal transitions; {4*states} directions checked.")
