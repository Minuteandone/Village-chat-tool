"""Independent-root and orientation checks for the cube-fold atlas."""
from collections import Counter
from census import atlas, canonical, frame_fold, vertex_fold

def verdict(normals):
    if normals is None:
        return "hinge conflict"
    return "net" if len(set(normals.values()))==6 else "overlap"

def main():
    d=atlas()
    assert d["growth"]==[1,1,2,5,12,35]
    assert d["verdicts"]=={"net":11,"overlap":16,"hinge conflict":8}
    assert d["shapes"][5]["overlap"]==["EF"]
    assert d["shapes"][5]["diagram"]==["AE","B.","CF","D."]
    assert [r["id"] for r in d["shapes"] if r["verdict"]=="net"]==[19,20,26,27,28,30,31,32,33,34,35]
    assert sum(len(r["witnesses"]) for r in d["shapes"])==9
    assert [r["path"] for r in d["shapes"][4]["witnesses"][0]]==["AEF","ABF"]
    for card in d["shapes"]:
        for pair in card["witnesses"]:
            by_letter={chr(65+i):p for i,p in enumerate(card["cells"])}
            ends=set()
            for row in pair:
                route=row["path"]
                for a,b in zip(route,route[1:]):
                    p,q=by_letter[a],by_letter[b]
                    assert abs(p[0]-q[0])+abs(p[1]-q[1])==1
                assert row["with_square"]!=route[1]
                ends.add(route[-1])
            assert len(ends)==1
    tests=0
    for case in d["shapes"]:
        source=case["cells"]
        for swap in (0,1):
            for sx in (1,-1):
                for sy in (1,-1):
                    points=tuple((5+sx*(y if swap else x),-2+sy*(x if swap else y)) for x,y in source)
                    assert canonical(points)==source
                    for root in range(6):
                        order=points[root:]+points[:root]
                        first=frame_fold(order)
                        second,verts=vertex_fold(order)
                        assert first==second and verdict(first)==case["verdict"]
                        if first is not None:
                            multiplicities=sorted(Counter(first.values()).values())
                            expected=sorted([len(p) for p in case["overlap"]]+[1]*(6-sum(map(len,case["overlap"]))))
                            assert multiplicities==expected
                            # Each flat-grid neighbor must still share its original edge.
                            for a in order:
                                for b in order:
                                    if abs(a[0]-b[0])+abs(a[1]-b[1])==1:
                                        assert len(set(verts[a])&set(verts[b]))==2
                        tests+=1
    assert tests==1680
    print("1,680 ordered roots, translations, and orientations agreed in both folding models.")

if __name__=="__main__":
    main()
