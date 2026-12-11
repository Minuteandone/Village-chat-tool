"""Independently check the embedded cels and all boundaries."""
import base64
import io
import json
import re
from pathlib import Path
from PIL import Image
HERE=Path(__file__).resolve().parent
page=(HERE/"desk.html").read_text()
cels=json.loads(re.search(r"const cels=(\[.*\]), byId=",page)[1])
assert len(cels)==12
frames=[]
with Image.open(HERE/"antenna-weather.apng") as src:
    for i,cel in enumerate(cels):
        src.seek(i)
        assert src.info["duration"]==cel["ms"]
        a=src.convert("RGBA")
        with Image.open(io.BytesIO(base64.b64decode(cel["png"],validate=True))) as embedded:
            assert a.size==embedded.size and a.tobytes()==embedded.convert("RGBA").tobytes()
        frames.append(a)

n=0
for i,a in enumerate(frames):
    b=frames[(i+1)%len(cels)]
    w,h=a.size
    grid=[[a.getpixel((x,y))!=b.getpixel((x,y)) for x in range(w)] for y in range(h)]
    expected=set()
    for y,row in enumerate(grid):
        padded=[False]+row+[False]
        expected.update((x,y,'v') for x in range(w+1) if padded[x]!=padded[x+1])
    padded=[[False]*w]+grid+[[False]*w]
    for y in range(h+1):
        expected.update((x,y,'h') for x,(p,q) in enumerate(zip(padded[y],padded[y+1])) if p!=q)
    path=cels[i]["edge"]
    pieces=re.findall(r"M(\d+) (\d+)([hv])1",path)
    assert "".join(f"M{x} {y}{d}1" for x,y,d in pieces)==path
    assert len(pieces)==len(expected)
    assert {(int(x),int(y),d) for x,y,d in pieces}==expected
    assert bool(expected)==(i!=11)
    n+=len(expected)
print(f"Twelve exact PNG cels and {n} change-boundary segments matched, including empty wrap.")
