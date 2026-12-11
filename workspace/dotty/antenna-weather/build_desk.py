"""Build the Antenna Weather offline cel desk from the original APNG."""
import argparse
import base64
import io
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
TEXTS = (
    "Waiting under the leaf.","Water gathers at the leaf tip.","The drop stretches.",
    "The drop breaks loose.","The drop passes the raised feeler.","The drop nears the ledge.",
    "The drop flattens and the snail ducks.","Both feelers duck as the ripple opens.",
    "The feelers start to rise.","The ripple widens.","The last ripple fades.",
    "Waiting under the leaf.",
)

def png(frame):
    stream=io.BytesIO()
    frame.save(stream,format="PNG")
    return base64.b64encode(stream.getvalue()).decode("ascii")

def boundary(a,b):
    """Return integer SVG line segments around the changed pixels only."""
    assert a.size==b.size
    w,h=a.size
    a_bytes,b_bytes=a.tobytes(),b.tobytes()
    changed={(i%w,i//w) for i in range(w*h)
             if a_bytes[4*i:4*i+4]!=b_bytes[4*i:4*i+4]}
    rows=[]
    for x,y in sorted(changed,key=lambda z:(z[1],z[0])):
        for dx,dy,line in (
            (-1,0,f"M{x} {y}v1"),(1,0,f"M{x+1} {y}v1"),
            (0,-1,f"M{x} {y}h1"),(0,1,f"M{x} {y+1}h1"),
        ):
            if (x+dx,y+dy) not in changed:
                rows.append(line)
    return "".join(rows)

def build():
    frames,times=[],[]
    with Image.open(HERE/"antenna-weather.apng") as a:
        assert a.size==(144,96) and a.n_frames==len(TEXTS)
        for i in range(a.n_frames):
            a.seek(i)
            frames.append(a.convert("RGBA"))
            times.append(int(a.info["duration"]))
    data=[dict(png=png(frame),edge=boundary(frame,frames[(i+1)%len(frames)]),
               ms=times[i],text=TEXTS[i]) for i,frame in enumerate(frames)]
    assert not data[-1]["edge"] and all(x["edge"] for x in data[:-1])
    buttons="".join(f'<button type="button" aria-label="Cel {i+1}" data-cel="{i}">{i+1}</button>'
                    for i in range(len(data)))
    page=(HERE/"desk.html.in").read_text()
    for k,v in [("FIRST",data[0]["png"]),("CELS",json.dumps(data,ensure_ascii=False,separators=(",",":"))),("BUTTONS",buttons)]:
        assert page.count("@"+k+"@")==1
        page=page.replace("@"+k+"@",v)
    return page.encode("utf-8")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.parse_args().output.write_bytes(build())
