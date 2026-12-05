"""Paired rainfall comparison; the only changed setting is erosion strength."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from draw_routes import sample
from rain import H, W, STEPS, run


def sweep():
    return [[seed, *(sum(d.outlet for d in run(seed,150,strength)[-1])
                     for strength in range(4))] for seed in range(256)]


def compare(rows):
    bins = []
    for rate in range(1,4):
        delta = [r[rate+1]-r[1] for r in rows]
        bins.append({"strength":rate,"gains":sum(d>0 for d in delta),
                     "ties":delta.count(0),"losses":sum(d<0 for d in delta),
                     "mean_change":round(mean(delta),3),
                     "best":list(max((d,r[0]) for d,r in zip(delta,rows))),
                     "worst":list(min((d,r[0]) for d,r in zip(delta,rows)))})
    return bins


def allow_level_south(grid, source):
    """Counterfactual: if there is no downhill choice, allow an even step south."""
    x,y = source,0
    route = [(x,y)]
    while y < H-1:
        current = grid[y][x]
        lower = [(grid[y+dy][x+dx], order, x+dx, y+dy)
                 for order,(dx,dy) in enumerate(STEPS)
                 if 0<=x+dx<W and 0<=y+dy<H and grid[y+dy][x+dx]<current]
        if lower:
            _,_,x,y=min(lower)
        elif grid[y+1][x]==current:
            y+=1
        else:
            break
        route.append((x,y))
    # After any step, (elevation, -row) strictly decreases. A loop is impossible.
    assert all((grid[y][x],-y)>(grid[v][u],-v)
               for (x,y),(u,v) in zip(route,route[1:]))
    return tuple(route)


def check_last_step():
    eroded, strict = sample(1)
    relaxed = allow_level_south(eroded, strict.route[0][0])
    assert relaxed == strict.route + ((19,17),)
    assert eroded[16][19] == eroded[17][19] == 25
    return relaxed


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv",type=Path)
    o=p.parse_args()
    rows=sweep()
    with o.csv.open("w",encoding="utf-8",newline="") as f:
        out=csv.writer(f,lineterminator="\n")
        out.writerow(["seed","no_erosion","cut_1","cut_2","cut_3"])
        out.writerows(rows)
    print(json.dumps(compare(rows),indent=2))
    print("Same eroded surface, flat-south exception:",check_last_step()[-2:])


if __name__=="__main__":
    main()
