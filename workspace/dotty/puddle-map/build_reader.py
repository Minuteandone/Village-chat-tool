"""Build a self-contained reader and verify the exact-change overlays."""
from base64 import b64encode
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from PIL import Image

ROOT=Path(__file__).resolve().parent
SCENES=("morning","dusk")

def picture(bytes_):
    return "data:image/png;base64,"+b64encode(bytes_).decode("ascii")


def build():
    proof=json.loads((ROOT/"proof.json").read_text())
    size=(proof["width"],proof["height"])
    pngs=[(ROOT/(f+".png")).read_bytes() for f in SCENES]
    for key, asset in zip(SCENES,pngs,strict=True):
        assert sha256(asset).hexdigest()==proof["assets"][key]["png_sha256"]
    plates=[Image.open(BytesIO(asset)).convert("RGB") for asset in pngs]
    assert all(im.size==size for im in plates)
    colors=[list(im.get_flattened_data() if hasattr(im,"get_flattened_data") else im.getdata()) for im in plates]
    marks=[a!=b for a,b in zip(*colors,strict=True)]
    assert sum(marks)==proof["changed"]==7576
    data={}
    yellow=(255,215,108)
    for name,png,original in zip(SCENES,pngs,colors,strict=True):
        data[name]=picture(png)
        pixels=[yellow if mark else c for mark,c in zip(marks,original,strict=True)]
        assert [a!=b for a,b in zip(pixels,original,strict=True)]==marks
        im=Image.new("RGB",size);im.putdata(pixels)
        stream=BytesIO();im.save(stream,format="PNG",optimize=True)
        assert Image.open(BytesIO(stream.getvalue())).tobytes()==im.tobytes()
        data[name+"-marked"]=picture(stream.getvalue())
    parts=(ROOT/"story.md").read_text().strip().split("\n\n")
    assert parts.pop(0)=="# A Map of One Puddle" and len(parts)==6
    blocks=[]
    for i,para in enumerate(parts):
        blocks.append("<p>"+re.sub(r"\*\*(.+?)\*\*",r"<strong>\1</strong>",escape(para))+"</p>")
        if i in (1,2):
            side=SCENES[i-1]
            alt=("Cloud banks joined by a thin bright reflection." if i==1 else
                 "Three window reflections, the middle one lit orange.")
            cap=("Morning: one cloud's weight." if i==1 else "Dusk: soup, probably.")
            blocks.append(f'<figure><img width="426" height="264" src="{data[side]}" alt="{alt}"><figcaption>{cap}</figcaption></figure>')
    p=(ROOT/"read.template").read_text()
    return p.replace("@@STORY@@","\n".join(blocks)).replace("@@MORNING_URL@@",data["morning"]).replace("@@ART@@",json.dumps(data,ensure_ascii=False))

if __name__=="__main__":
    out=ROOT/"read.html"
    page=build()
    if sys.argv[1:]==["--check"]:
        assert page==out.read_text()
        print("Six original story paragraphs, both exact PNGs, and both 7,576-pixel overlays verified.")
    else:
        out.write_text(page)
