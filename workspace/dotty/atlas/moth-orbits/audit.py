"""Check the seven-point Quiet Moth overlay using only its graph6 and coordinates."""
from itertools import combinations, permutations
import json

CODE="FEzeW"
POINTS=((88,78),(152,78),(120,118),(120,32),(96,114),(144,114),(120,76))


def decode_short(token):
    if not token or not 63<=ord(token[0])<=125:
        raise ValueError("Expected short graph6 notation")
    n=ord(token[0])-63
    pairs=[(i,j) for j in range(n) for i in range(j)]
    digits=[ord(c)-63 for c in token[1:]]
    if len(digits)!=(len(pairs)+5)//6 or any(not 0<=d<=63 for d in digits):
        raise ValueError("Invalid short graph6 edge bits")
    bits=[d>>shift&1 for d in digits for shift in range(5,-1,-1)]
    if any(bits[len(pairs):]):
        raise ValueError("Nonzero padding")
    return n,{pair for pair,bit in zip(pairs,bits) if bit}


def squared_distance(i,j):
    (x,y),(u,v)=POINTS[i],POINTS[j]
    return (x-u)**2+(y-v)**2


def audit():
    n, edges=decode_short(CODE)
    verts=tuple(range(n))
    all_pairs=tuple(combinations(verts,2))
    neighbors=[{v for v in verts if tuple(sorted((u,v))) in edges} for u in verts]
    automorphisms=[]
    euclidean=[]
    common=[]
    for perm in permutations(verts):
        mapped={tuple(sorted((perm[i],perm[j]))) for i,j in edges}
        metric=all(squared_distance(i,j)==squared_distance(perm[i],perm[j]) for i,j in all_pairs)
        if metric:
            euclidean.append(perm)
        if mapped==edges:
            automorphisms.append(perm)
            if metric:
                common.append(perm)
    orbits=sorted({tuple(sorted({p[i] for p in automorphisms})) for i in verts},key=lambda a:(len(a),a))
    reflect=tuple(POINTS.index((240-x,y)) for x,y in POINTS)
    dominant=[]
    for mask in range(1<<n):
        members={i for i in verts if mask>>i&1}
        if all(not(neighbors[u]&members) for u in members) and all(
                neighbors[u]&members for u in set(verts)-members):
            dominant.append(sorted(members))
    triangles=[sum((i,j) in edges for i,j in combinations(sorted(group),2)) for group in neighbors]
    assert len(edges)==12 and sorted(map(len,neighbors))==[2,2,4,4,4,4,4]
    assert len(automorphisms)==8 and orbits==[(6,),(2,3),(0,1,4,5)]
    assert euclidean==common and set(euclidean)=={verts,reflect}
    assert dominant==[[0,1,2],[3,4,5],[2,3,6]]
    assert triangles==[2,2,0,0,2,2,4]
    return dict(graph=CODE,edges=sorted(edges),automorphisms=len(automorphisms),
                orbits=orbits,point_symmetries=len(euclidean),reflection=reflect, permutations=automorphisms,
                reflection_fixed=[i for i,v in enumerate(reflect) if i==v],
                independent_dominating_sets=dominant,triangles_at_vertices=triangles)


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))
