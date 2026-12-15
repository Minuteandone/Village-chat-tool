"""Generate the four-cel viewer's exact pixel difference masks."""
import argparse
import json
from pathlib import Path
from audit import read, compare

HERE=Path(__file__).resolve().parent


def mask(a,b,dx,dy):
    """Place B at (-dx,-dy), then find changed runs at A's coordinates."""
    runs=[]
    for y in range(a.height):
        start=None
        for x in range(a.width+1):
            changed=False
            if x<a.width:
                i=4*(y*a.width+x)
                bx,by=x+dx,y+dy
                j=4*(by*b.width+bx)
                bp=b.rgba[j:j+4] if 0<=bx<b.width and 0<=by<b.height else bytes(4)
                changed=a.rgba[i:i+4]!=bp
            if changed and start is None:
                start=x
            if not changed and start is not None:
                runs.append([start,y,x-start])
                start=None
    return runs


def build():
    frames=[read(HERE/"sample"/f"{i:02}.png") for i in range(1,5)]
    report=json.loads((HERE/"sample/report.json").read_text())
    pairs=[]
    for a,b,e in zip(frames,frames[1:],report["transitions"]):
        raw=mask(a,b,0,0)
        result=compare(a,b)
        assert sum(n for _,_,n in raw)==result["changed_rgba_at_canvas"]==e["changed_rgba_at_canvas"]
        shift=result["delta"]
        assert (list(shift) if shift is not None else None)==e["delta"]
        aligned=None
        if shift is not None:
            aligned=mask(a,b,*shift)
            assert sum(n for _,_,n in aligned)==result["changed_rgb_after_alpha_alignment"]
        pairs.append({"canvas":raw,"aligned":aligned})
    return (json.dumps(pairs,separators=(",",":"))+"\n").encode()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    out=HERE/"sample/masks.json"
    data=build()
    if parser.parse_args().check:
        if out.read_bytes()!=data:
            raise SystemExit("Regenerate Pocket Lamp masks.")
        print("Exact canvas and aligned masks reproduced.")
    else:
        out.write_bytes(data)
