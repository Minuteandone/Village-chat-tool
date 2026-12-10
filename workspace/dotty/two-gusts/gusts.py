"""Compare east-then-north and north-then-east on a bounded wind map."""
import argparse
from itertools import product
import json

GUSTS = {"E": (1,0), "N": (0,1)}


def trace(start, order, width, height, rocks=()):
    x, y = start
    route = [start]
    for turn in order:
        dx, dy = GUSTS[turn]
        nx, ny = x+dx, y+dy
        if 0 <= nx < width and 0 <= ny < height and (nx,ny) not in rocks:
            x, y = nx, ny
        route.append((x,y))
    return route


def compare(width, height, rock=None):
    rocks = () if rock is None else (rock,)
    result = []
    for start in product(range(width), range(height)):
        if start in rocks:
            continue
        en = trace(start,"EN",width,height,rocks)
        ne = trace(start,"NE",width,height,rocks)
        if en[-1] != ne[-1]:
            result.append(dict(start=start,east_first=en,north_first=ne))
    return result


def verify():
    boards = starts = 0
    for w,h in product(range(3,13),repeat=2):
        if compare(w,h):
            raise AssertionError((w,h,"empty map did not commute"))
        for x,y in product(range(1,w-1),range(1,h-1)):
            actual = {r["start"] for r in compare(w,h,(x,y))}
            if actual != {(x-1,y),(x,y-1),(x-1,y-1)}:
                raise AssertionError((w,h,x,y,actual))
            boards += 1
            starts += w*h-1
    return boards, starts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--width",type=int,default=5)
    p.add_argument("--height",type=int,default=5)
    choice = p.add_mutually_exclusive_group()
    choice.add_argument("--rock",nargs=2,type=int,metavar=("X","Y"))
    choice.add_argument("--clear",action="store_true")
    p.add_argument("--json",action="store_true")
    p.add_argument("--verify",action="store_true")
    a = p.parse_args()
    if a.verify:
        b,s = verify()
        print(f"Verified {b:,} one-rock boards and {s:,} starts, plus 100 empty boards.")
        return
    w,h = a.width,a.height
    if not (1 <= w <= 100 and 1 <= h <= 100):
        p.error("width and height must be between 1 and 100")
    r = None if a.clear else tuple(a.rock) if a.rock else (w//2,h//2)
    if r is not None and not (0 <= r[0] < w and 0 <= r[1] < h):
        p.error("rock must be inside the map")
    cases = compare(w,h,r)
    if a.json:
        print(json.dumps(dict(width=w,height=h,rock=r,disagreement=cases),indent=2))
        return
    bad = {case["start"] for case in cases}
    def glyph(x,y):
        return "#" if (x,y)==r else "*" if (x,y) in bad else "."
    for y in reversed(range(h)):
        print(f"{y:3}  "+" ".join(glyph(x,y) for x in range(w)))
    print(f"     {len(cases)} starts with different landings (*). Rock = #. North is up.")
    for case in cases:
        a,b = case["east_first"],case["north_first"]
        print(f"{case['start']}:  E,N {a[1]} → {a[2]}   |   N,E {b[1]} → {b[2]}")


if __name__ == "__main__":
    main()
