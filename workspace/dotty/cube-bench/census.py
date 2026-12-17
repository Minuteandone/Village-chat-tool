"""Enumerate free six-square shapes and test their cube folds."""
from argparse import ArgumentParser
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import json

DIRS=((1,0),(0,1),(-1,0),(0,-1))  # E, S, W, N
HERE=Path(__file__).resolve().parent

def normalize(points):
    x0=min(x for x,y in points); y0=min(y for x,y in points)
    return tuple(sorted((x-x0,y-y0) for x,y in points))

def canonical(points):
    return min(normalize([(sx*(y if swap else x),sy*(x if swap else y)) for x,y in points])
               for swap in (0,1) for sx in (1,-1) for sy in (1,-1))

def shapes():
    frontier={((0,0),)}
    counts=[len(frontier)]
    for _ in range(5):
        expanded=set()
        for shape in frontier:
            cells=set(shape)
            for x,y in shape:
                for dx,dy in DIRS:
                    p=x+dx,y+dy
                    if p not in cells:
                        expanded.add(canonical((*shape,p)))
        frontier=expanded
        counts.append(len(frontier))
    return sorted(frontier),counts

def exhaust():
    """Independently enumerate placements directly within a 6×6 bounding box."""
    neighbors=[]
    for p in range(36):
        x,y=p%6,p//6
        neighbors.append(sum(1 << (6*(y+dy)+x+dx) for dx,dy in DIRS
                             if 0<=x+dx<6 and 0<=y+dy<6))
    bits=[1<<i for i in range(36)]
    left=sum(bits[::6])
    unique=set()
    fixed=0
    for p0,p1,p2,p3,p4,p5 in combinations(range(36),6):
        if p0>=6: break
        mask=bits[p0]|bits[p1]|bits[p2]|bits[p3]|bits[p4]|bits[p5]
        if not mask&left: continue
        unseen=mask^bits[p0]
        wave=bits[p0]
        while wave and unseen:
            probe=wave&-wave
            wave^=probe
            joined=unseen&neighbors[probe.bit_length()-1]
            wave|=joined
            unseen^=joined
        if not unseen:
            fixed+=1
            unique.add(canonical(tuple((i%6,i//6) for i in (p0,p1,p2,p3,p4,p5))))
    return sorted(unique),fixed

def propagated(cells,seed,hinge):
    frames={cells[0]:seed}
    todo=deque([cells[0]])
    lookup=set(cells)
    while todo:
        x,y=todo.popleft()
        for i,(dx,dy) in enumerate(DIRS):
            dest=(x+dx,y+dy)
            if dest not in lookup: continue
            moved=hinge(frames[x,y],i)
            if dest in frames:
                if frames[dest]!=moved:return None
            else:
                frames[dest]=moved
                todo.append(dest)
    assert len(frames)==6
    return frames

BASIS=((1,0,0),(0,1,0),(0,0,1))
BASE_VERTICES=((0,0,0),(1,0,0),(1,1,0),(0,1,0))

def frame_hinge(frame,d):
    def neg(v):return tuple(-x for x in v)
    r,s,n=frame
    return ((neg(n),s,r),(r,neg(n),s),(n,s,neg(r)),(r,n,neg(s)))[d]

def frame_fold(cells):
    """Propagate right, down, and outward unit vectors across each paper hinge."""
    frames=propagated(cells,BASIS,frame_hinge)
    return None if frames is None else {p:f[2] for p,f in frames.items()}

def vertex_hinge(c,d):
    a,b,e,f=c                     # TL, TR, BR, BL
    axis=next(i for i in range(3) if len({p[i] for p in c})==1)
    inner=1-2*a[axis]
    def up(v):return tuple(u+(inner if j==axis else 0) for j,u in enumerate(v))
    return ((b,up(b),up(e),e),(f,e,up(e),up(f)),(up(a),a,f,up(f)),(up(a),up(b),b,a))[d]

def vertex_fold(cells):
    """Track ordered integer corners on the unit cube using shared edges."""
    frames=propagated(cells,BASE_VERTICES,vertex_hinge)
    if frames is None:return None,None
    normals={}
    for p,c in frames.items():
        axes=[i for i in range(3) if len({v[i] for v in c})==1]
        assert len(axes)==1 and all(z in (0,1) for point in c for z in point)
        axis=axes[0]; sign=(2*c[0][axis]-1)*(-1 if axis==2 else 1)
        normals[p]=tuple(sign if i==axis else 0 for i in range(3))
    return normals,frames

def diagram(cells):
    return ["".join(chr(65+cells.index((x,y))) if (x,y) in cells else "."
                    for x in range(1+max(a for a,b in cells)))
            for y in range(1+max(b for a,b in cells))]

def witnesses(cells):
    """Find four-square loops and record the two paths to their far corner."""
    names={p:chr(65+i) for i,p in enumerate(cells)}
    result=[]
    for x,y in cells:
        block=((x,y),(x+1,y),(x,y+1),(x+1,y+1))
        if not all(p in names for p in block): continue
        a,b,c,d=(names[p] for p in block)
        routes=[]
        # East, then south reaches the same face as the south neighbor,
        # while south, then east reaches the east neighbor's face.
        for turn,other,first,occupant in ((0,1,b,c),(1,0,c,b)):
            good=frame_hinge(frame_hinge(BASIS,turn),other)[2]
            assert good==frame_hinge(BASIS,other)[2]
            end=vertex_hinge(vertex_hinge(BASE_VERTICES,turn),other)
            assert set(end)==set(vertex_hinge(BASE_VERTICES,other))
            routes.append(dict(path=a+first+d,face=good,with_square=occupant))
        assert routes[0]["face"]!=routes[1]["face"]
        result.append(routes)
    return result

def atlas():
    catalog,growth=shapes()
    result=[]
    for j,cells in enumerate(catalog,1):
        primary=frame_fold(cells)
        proof,vertices=vertex_fold(cells)
        assert primary==proof
        if primary is None:
            verdict="hinge conflict"; pairs=[]
        else:
            verdict="net" if len(set(primary.values()))==6 else "overlap"
            pairs=["".join(chr(65+i) for i in range(6) if primary[cells[i]]==face)
                   for face,n in Counter(primary.values()).items() if n>1]
        proof_paths=witnesses(cells)
        assert bool(proof_paths)==(verdict=="hinge conflict")
        result.append(dict(id=j,cells=cells,diagram=diagram(cells),verdict=verdict,
                           overlap=pairs,corners=None if vertices is None else [vertices[p] for p in cells],
                           witnesses=proof_paths))
    return dict(growth=growth,verdicts=dict(Counter(r["verdict"] for r in result)),shapes=result)

def main():
    parser=ArgumentParser()
    parser.add_argument("--exhaustive",action="store_true",help="also check against all 6×6 placements")
    parser.add_argument("--build",action="store_true",help="write atlas.json")
    parser.add_argument("--check",action="store_true",help="verify atlas.json")
    parser.add_argument("--shape",type=int,choices=range(1,36),metavar="1-35",help="print one shape")
    args=parser.parse_args()
    data=atlas()
    if args.exhaustive:
        candidates,fixed=exhaust()
        assert candidates==[r["cells"] for r in data["shapes"]]
        print(f"{fixed} oriented placements with translation removed; both enumeration methods agree.")
    raw=json.dumps(data,separators=(",",":"))+"\n"
    path=HERE/"atlas.json"
    if args.build:path.write_text(raw)
    if args.check:assert path.read_text()==raw
    if args.shape:
        r=data["shapes"][args.shape-1]
        print("\n".join(r["diagram"]),r["verdict"],sep="\n")
        if r["overlap"]:print("Face collisions:",", ".join(r["overlap"]))
    else:
        print("Shapes by size:",*data["growth"])
        for k,n in data["verdicts"].items():print(f"{k}: {n}")

if __name__=="__main__":main()
