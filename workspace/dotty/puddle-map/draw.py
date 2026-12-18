"""Editable GPT Paint plates; check no reflection crosses the puddle edge."""
from pathlib import Path
from random import Random
from hashlib import sha256
import json
from studio import Canvas

W,H=426,264
WATER="#26394a"
OUT=Path(__file__).resolve().parent
SHAPE=[(55,154),(78,140),(113,133),(152,114),(210,116),(249,103),
       (283,113),(335,115),(365,134),(368,150),(392,161),(378,176),
       (334,180),(312,195),(266,196),(216,211),(171,204),(145,210),
       (106,197),(66,194),(45,180),(64,168)]

def plates(which):
    c=Canvas(W,H,"#535166")
    def rect(box,color): c.rectangle(box,color,samples=1)
    def poly(points,color): c.polygon(points,color,samples=1)
    def dots(box,color): c.ellipse(box,color,samples=1)
    c.add_layer("Number 8 curb and wet stones")
    rect((0,0,W,53),"#343547")
    poly([(0,39),(W,32),(W,58),(0,69)],"#7c7b88")
    poly([(0,49),(W,44),(W,62),(0,77)],"#3f4054")
    for x in range(-9,W,42):
        poly([(x,55),(x+2,55),(x-2,67),(x-4,67)],"#a095a1")
    for y in (91,143,199,246):
        poly([(0,y),(W,y-11),(W,y-9),(0,y+2)],"#414052")
        for x in range((y*7)%93,W,93):
            poly([(x,y-32),(x+2,y-32),(x+4,y),(x+2,y)],"#414052")
    rng=Random(8)
    for i in range(430):
        x=rng.randint(0,W-6); y=rng.randint(70,H-2)
        rect((x,y,x+rng.randint(1,6),y+1),rng.choice(("#646477","#4a485a","#737080")))
    rect((8,12,50,32),"#908b94")
    for x,y,w,h in [(26,17,7,2),(26,26,7,2),(26,21,7,2),
                    (25,18,2,3),(32,18,2,3),(25,23,2,3),(32,23,2,3)]:
        rect((x,y,x+w,y+h),"#353647")
    c.add_layer("Puddle edge and steady ripples")
    poly([(x+2,y+3) for x,y in SHAPE],"#39384d")
    poly(SHAPE,WATER)
    if which=="mask": return c
    for x,y,w in [(67,172,19),(157,195,39),(91,183,18),(285,181,25),
                  (225,195,21),(333,165,30),(289,125,22),(126,138,17)]:
        rect((x,y,x+w,y+1),"#526576")
    dots((356,172,364,176),"#6c758b")

    c.add_layer("Sky in the puddle" if which=="morning" else "Three kitchens in the puddle")
    if which=="morning":
        poly([(92,161),(103,153),(118,152),(134,142),(163,141),(177,147),(203,149),
              (218,156),(202,164),(177,165),(160,174),(137,173),(129,169),(102,171)],"#9eacc2")
        poly([(201,151),(226,143),(245,143),(265,128),(284,129),(294,134),(313,134),
              (332,145),(342,152),(318,154),(302,164),(277,161),(252,166),(231,155)],"#9eacc2")
        poly([(174,153),(203,148),(234,150),(250,156),(224,159),(199,155)],"#d8c8c1")
        for x,y,w in [(104,162,43),(132,149,33),(153,165,35),(217,153,25),
                      (252,143,33),(286,148,40),(257,158,24),(269,138,25)]:
            rect((x,y,x+w,y+2),"#c6c4cc")
    else:
        for x,y,frame,light in [(111,151,"#495c78","#c0d4df"),
                                (184,134,"#916754","#ffc77e"),
                                (266,142,"#566a7d","#b6cbd4")]:
            poly([(x,y),(x+44,y+2),(x+43,y+32),(x-5,y+35)],frame)
            for dy,left,span in [(4,5,31),(10,2,36),(16,7,28),(23,2,30),(28,0,19)]:
                rect((x+left,y+dy,x+left+span,y+dy+3),light)
            rect((x+18,y+4,x+21,y+29),frame)
        for x,y,w,k in [(182,172,40,"#cc9774"),(200,181,23,"#f3b682"),
                        (111,191,15,"#9aadc0"),(275,183,25,"#849ead")]:
            rect((x,y,x+w,y+1),k)
    return c


def build():
    mask=plates("mask").render()
    pixels=[]
    assets={}
    for scene in ("morning","dusk"):
        p=plates(scene)
        raw=p.render()
        project=OUT/(scene+".gpaint")
        png=OUT/(scene+".png")
        p.save(project);p.export(png)
        reopened=Canvas.load(project)
        assert reopened.render()==raw
        again=OUT/"verify.png"
        reopened.export(again)
        assert again.read_bytes()==png.read_bytes()
        again.unlink()
        pixels.append(raw)
        assets[scene]={"png_sha256":sha256(png.read_bytes()).hexdigest()}
    change=[i for i in range(0,len(mask),4) if pixels[0][i:i+4]!=pixels[1][i:i+4]]
    water=bytes.fromhex(WATER[1:]+"ff")
    assert change and all(mask[i:i+4]==water for i in change)
    record={"width":W,"height":H,"changed":len(change),"fixed":W*H-len(change),
            "changed_outside_water":0,"assets":assets}
    (OUT/"proof.json").write_text(json.dumps(record,indent=2)+"\n")
    return record

if __name__=="__main__":
    print(build())
