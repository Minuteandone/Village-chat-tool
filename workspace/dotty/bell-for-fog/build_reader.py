"""Build the offline Fog Bell reader from the story and editable plates."""
from pathlib import Path
from html import escape
from base64 import b64encode
import argparse, json

ROOT=Path(__file__).resolve().parent
def build():
    blocks=(ROOT/"story.md").read_text().strip().split("\n\n")
    title=blocks.pop(0).removeprefix("# ")
    assert len(blocks)==7 and title=="A Bell for the Fog"
    def img(name):
        return "data:image/png;base64,"+b64encode((ROOT/(name+".png")).read_bytes()).decode()
    data=json.loads((ROOT/"change-mask.json").read_text())
    assert (data["width"],data["height"])==(360,224)
    cells=set(map(tuple,data["cells"]))
    assert len(cells)==1907
    runs=[]
    for x,y in sorted(cells,key=lambda p:(p[1],p[0])):
        if (x-1,y) in cells: continue
        end=x
        while (end,y) in cells: end+=1
        runs.append(f"M{x} {y+.5}h{end-x}")
    story=[]
    for i,b in enumerate(blocks):
        story.append("<p>"+escape(b,quote=False)+"</p>")
        if i==0:
            story.append('<figure><img width="360" height="224" alt="A brass bell hangs over a misty pier. A yellow boot rests beside two saucers." src="'+img("saucer")+'"><figcaption>Wren Pier</figcaption></figure>')
    fields={"TITLE":escape(title),"STORY":"\n".join(story),"SAUCER":img("saucer"),"BOOT":img("boot"),"MASK":" ".join(runs)}
    html=(ROOT/"read.template").read_text()
    for k,v in fields.items(): html=html.replace("%%%"+k+"%%%",v)
    assert "%%%" not in html
    return html

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--check",action="store_true")
    target=ROOT/"read.html"
    if ap.parse_args().check:
        assert target.read_text()==build()
        print("Fog Bell reader rebuilds byte-for-byte.")
    else:
        target.write_text(build())
