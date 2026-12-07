"""Audit the printed cells and keys, independently of the game engine."""
from collections import deque
from itertools import combinations
from pathlib import Path

import fitz

p = Path(__file__).resolve().with_name("listening-party.pdf")
doc = fitz.open(p)
assert len(doc) == 2 and all((s.rect.width, s.rect.height)==(612,792) for s in doc)
assert "Suggested sockets" not in doc[0].get_text()
assert "KEEPER ONLY" in doc[1].get_text()

def read(page,x,y,w,h):
    return doc[page].get_text(clip=fitz.Rect(x,y,x+w,y+h)).strip()

checks=0
for top, rows, cols, gamepath, default in (
    (149,4,5,"AC","4 and 6"), (340,5,6,"AB","2 and 4"), (531,5,7,"ABC","2 and 7")
):
    grid={(y,x):read(0,42+x*24,top+35+y*24,24,24)
          for y in range(rows) for x in range(cols)}
    assert all(len(c)==1 and c in ".#ABCDE123456789" for c in grid.values())
    assert read(1,401,top+57,85,26)==default
    open_cells={p for p,c in grid.items() if c!="#"}
    sockets=sorted((c,p) for p,c in grid.items() if c.isdigit())
    stations=sorted((c,p) for p,c in grid.items() if c.isupper())
    matrix={}
    for i,(label, origin) in enumerate(stations,1):
        assert read(1,42,top+35+20*i,52,20)==label
        visited={origin:0}; q=deque([origin])
        while q:
            y,x=q.popleft()
            for nxt in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                if nxt in open_cells and nxt not in visited:
                    visited[nxt]=visited[(y,x)]+1; q.append(nxt)
        matrix[label]={}
        for j,(socket,pos) in enumerate(sockets):
            assert read(1,94+34*j,top+35,34,20)==socket
            val=int(read(1,94+34*j,top+35+20*i,34,20))
            assert val==visited[pos], (label,socket,val,visited[pos])
            matrix[label][socket]=val
            checks+=1
    target=tuple(default.split(" and "))
    signature=lambda pair: tuple(sorted(matrix[s][p] for p in pair) for s in gamepath)
    assert [pair for pair in combinations([s for s,_ in sockets],2)
            if signature(pair)==signature(target)]==[target]
assert checks==86
print("Two Letter pages: all 85 map cells and 86 distances read from PDF; three suggested pairs uniquely solved.")
