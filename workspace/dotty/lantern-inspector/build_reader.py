"""Build the offline reader and its exact-geometry mask from the story and art."""
from argparse import ArgumentParser
from base64 import b64encode
from html import escape
from pathlib import Path
import json
import re
from struct import unpack

HERE=Path(__file__).resolve().parent

def render():
    spec=json.loads((HERE/"comparison.json").read_text())
    width,height=spec["width"],spec["height"]
    assert (width,height)==(400,248)
    rects=spec["fixed_windows"]
    assert len(rects)==2 and rects[0][2]<rects[1][0]
    assert all(0<x0<x1<width and 0<y0<y1<height and
               (x1-x0)*(y1-y0)==spec["pixels_per_window"]
               for x0,y0,x1,y1 in rects)
    def image(name):
        raw=(HERE/name).read_bytes()
        assert raw[:8]==b"\x89PNG\r\n\x1a\n" and unpack(">II",raw[16:24])==(width,height)
        return "data:image/png;base64,"+b64encode(raw).decode("ascii")
    def rectangle(x0,y0,x1,y1):
        return f"M{x0} {y0}H{x1}V{y1}H{x0}Z"
    path=" ".join(rectangle(*r) for r in [(0,0,width,height),*rects])
    blocks=(HERE/"story.md").read_text().strip().split("\n\n")
    assert blocks.pop(0)=="# The Lantern Inspector"
    story,alt=[],{}
    for block in blocks:
        match=re.fullmatch(r"!\[([^\]]+)\]\((collars|plain)\.png\)",block)
        if match:
            description,name=match.groups()
            alt[name]=escape(description,quote=True)
            story.append(f'<figure><img alt="{alt[name]}" src="{image(name+".png")}" width="{width}" height="{height}"></figure>')
        else:
            story.append("<p>"+escape(block).replace("*still some left*","<em>still some left</em>")+"</p>")
    assert len(story)==10 and list(alt)==["collars","plain"]
    fields={"STORY":"\n".join(story),"COLLARS":image("collars.png"),"PLAIN":image("plain.png"),
            "ALT":alt["collars"],"ALT_PLAIN":alt["plain"],"MASK":path}
    return re.sub(r"@([A-Z_]+)@",lambda m:fields[m[1]],(HERE/"read.template.html").read_text())

if __name__=="__main__":
    p=ArgumentParser()
    p.add_argument("--check",action="store_true")
    generated=render()
    out=HERE/"read.html"
    if p.parse_args().check:
        if out.read_text()!=generated:
            p.exit(1,"Reader is stale.\n")
        print("Verified the exact story, two image embeds, and mask cutout geometry.")
    else:
        out.write_text(generated)
