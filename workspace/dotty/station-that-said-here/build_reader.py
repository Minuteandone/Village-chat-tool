"""Generate a single-page offline edition from the story and exact PNGs."""
from base64 import b64encode
from html import escape
import json
from pathlib import Path
import sys

HOME=Path(__file__).resolve().parent
def image(file):return b64encode((HOME/file).read_bytes()).decode("ascii")
next_image=image("next.png")
here_image=image("here.png")
source=(HOME/"story.md").read_text().strip().split("\n\n")
assert source.pop(0)=="# The Station That Said Here"
paragraphs=[f"<p>{escape(p,quote=False)}</p>" for p in source]
paragraphs.insert(1,'<figure id="first-art"><div class="frame"><img id="opening" width="360" height="224" alt="A kettle and cup in Bell Street’s old ticket window, under a four-letter NEXT sign." src="data:image/png;base64,'+next_image+'"></div><figcaption>Bell Street, at the old ticket window.</figcaption></figure>')
mask=json.loads((HOME/"change-mask.json").read_text())
cells={tuple(p) for p in mask["cells"]}
assert len(cells)==len(mask["cells"])==512
assert (mask["width"],mask["height"])==(360,224)
assert all(115<=x<245 and 62<=y<107 for x,y in cells)
runs=[]
for y in sorted({y for _,y in cells}):
    xs=sorted(x for x,yy in cells if yy==y)
    start=last=xs[0]
    for x in [*xs[1:],361]:
        if x!=last+1:
            runs.append(f"M{start} {y}h{last-start+1}v1H{start}Z")
            start=x
        last=x
template=(HOME/"reader.template").read_text()
for k,v in {"STORY":"\n".join(paragraphs),"NEXT":next_image,"HERE":here_image,"MASK":"".join(runs)}.items():
    assert template.count(f"@{k}@")==1
    template=template.replace(f"@{k}@",v)
dest=Path(sys.argv[1]) if len(sys.argv)>1 else HOME/"read.html"
dest.write_text(template)
