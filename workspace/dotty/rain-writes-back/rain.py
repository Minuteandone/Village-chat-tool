"""A tiny, deliberately unphysical rain-etching sandbox."""
from argparse import ArgumentParser
from dataclasses import dataclass
from pathlib import Path
from itertools import islice
from random import Random
import json

W, H = 24, 18
FLOOR = 0
STEPS = ((0, 1), (-1, 0), (1, 0), (0, -1))


def terrain(seed, w=W, h=H):
    """An integer hillside. Small banks sometimes divert or stall drops."""
    if w < 3 or h < 3:
        raise ValueError("terrain needs at least three rows and columns")
    rng = Random(seed)
    band = [rng.randrange(12) for _ in range(w)]
    tall = [[rng.randrange(17) for _ in range(w)] for _ in range(h)]
    return [[(h - y) * 12 + band[x] + tall[y][x] +
             7 * int((x + y // 3) % 9 == 0)
             for x in range(w)] for y in range(h)]


@dataclass(frozen=True)
class Drop:
    route: tuple
    removed: int
    outlet: bool


def rain_once(grid, source_x, erosion=1):
    """Read one fixed surface, trace strictly downhill, then lower departures."""
    w, h = len(grid[0]), len(grid)
    if not 0 <= source_x < w or erosion < 0:
        raise ValueError("invalid source column or erosion")
    x, y = source_x, 0
    route = [(x,y)]
    while y < h - 1:
        next_move = None
        best = grid[y][x]
        for dx, dy in STEPS:
            xx, yy = x + dx, y + dy
            if 0 <= xx < w and 0 <= yy < h and grid[yy][xx] < best:
                best = grid[yy][xx]
                next_move = (xx, yy)
        if next_move is None:
            break
        x, y = next_move
        route.append(next_move)
    removed = 0
    for xx, yy in route[:-1]:
        delta = min(grid[yy][xx] - FLOOR, erosion)
        grid[yy][xx] -= delta
        removed += delta
    return Drop(tuple(route), removed, y == h - 1)


def run(seed, count, erosion=1, drops=None):
    """Use a separate random stream for rain, or inject exact source columns."""
    if count < 0:
        raise ValueError("count cannot be negative")
    grid = terrain(seed)
    start = [r.copy() for r in grid]
    rng = Random(seed ^ 0xa091)
    sources = iter(drops) if drops is not None else iter(lambda: rng.randrange(W), None)
    routes = [rain_once(grid, x, erosion) for x in islice(sources,count)]
    if len(routes) != count:
        raise ValueError("not enough drop columns for the requested run")
    return start, grid, routes


def summary(before, after, drops):
    lost = sum(map(sum, before)) - sum(map(sum, after))
    carried_out = sum(d.removed for d in drops if d.outlet)
    return {
        "drops": len(drops),
        "reach_bottom": sum(d.outlet for d in drops),
        "stop_above_bottom": sum(not d.outlet for d in drops),
        "lowered_cells": sum(a > b for arow, brow in zip(before, after) for a,b in zip(arow,brow)),
        "removed": lost,
        "removed_by_exiting_drops": carried_out,
        "removed_by_stalled_drops": lost - carried_out,
        "bottom_outlets": sorted({d.route[-1][0] for d in drops if d.outlet}),
    }


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=168)
    p.add_argument("--drops",type=int,default=150)
    p.add_argument("--erosion",type=int,choices=(0,1,2,3),default=1)
    p.add_argument("--json",type=Path,help="save full before/after data plus traced paths")
    o = p.parse_args()
    before,after,trace=run(o.seed,o.drops,o.erosion)
    report=summary(before,after,trace)
    print(json.dumps(report,indent=2))
    if o.json:
        data={"seed":o.seed,"erosion":o.erosion,"before":before,"after":after,
              "drops":[{"route":d.route,"removed":d.removed,"outlet":d.outlet} for d in trace],"report":report}
        o.json.write_text(json.dumps(data,indent=None)+"\n",encoding="utf-8")

if __name__=="__main__":
    main()
