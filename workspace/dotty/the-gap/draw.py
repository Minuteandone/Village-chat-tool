"""Draw the museum case as separately editable GPT Paint layers."""
import argparse
import math
from pathlib import Path
import random

from studio import Canvas

WIDTH, HEIGHT = 384, 256
SHAPE = [
    ("M",-91,0),("C",-91,-16,-76,-26,-55,-25),
    ("C",-33,-24,-25,-9,-18,-6),("C",4,-5,18,-4,32,-5),
    ("L",36,-3),("L",40,-6),("C",53,-7,72,-8,86,-8),
    ("C",96,-8,96,8,86,8),("C",70,8,50,6,35,5),
    ("C",15,4,-4,5,-18,6),("C",-25,9,-33,24,-55,25),
    ("C",-76,26,-91,16,-91,0),("Z",),
]
HOLE = [
    ("M",-66,-6),("C",-61,-6,-59,-3,-59,0),("C",-59,4,-62,6,-66,6),
    ("C",-71,6,-73,3,-73,0),("C",-73,-3,-70,-6,-66,-6),("Z",),
]

def path_at(segments, ox, oy, angle=0, sx=1, sy=1):
    s,c=math.sin(math.radians(angle)),math.cos(math.radians(angle))
    out=[]
    for cmd,*pts in segments:
        coordinates=[]
        for x,y in zip(pts[::2],pts[1::2]):
            coordinates += [ox+x*sx*c-y*sy*s, oy+x*sx*s+y*sy*c]
        out.append((cmd,*coordinates))
    return out

def draw():
    p=Canvas(WIDTH,HEIGHT,"#192424")
    p.set_quality(2)
    rule=lambda a,b,col,weight=1:p.stroke([a,b],col,width=weight)
    p.add_layer("Walnut display case")
    p.rectangle((13,18,371,238),"#522f29","#150d13",4)
    p.polygon([(14,17),(370,17),(357,33),(27,33)],"#85503b")
    p.polygon([(14,17),(27,33),(27,211),(14,236)],"#6b3a2d")
    p.polygon([(370,17),(358,34),(358,212),(370,237)],"#432526")
    p.polygon([(14,237),(27,211),(358,211),(370,237)],"#754331")
    p.rectangle((28,33,358,212),"#c49155","#2c1c20",3)
    p.rectangle((33,38,353,207),"#30342f")
    for x,y in [(21,26),(362,26),(21,227),(362,227)]:
        p.ellipse((x-2.6,y-2.6,x+2.6,y+2.6),"#e5b772","#2f1e20",1)
        rule((x-1,y+1),(x+1,y-1),"#67422e")
    rule((33,216),(346,216),"#ad6d4e")
    rule((31,232),(350,232),"#57282c")
    p.add_layer("Velvet")
    p.rectangle((35,40,351,205),"#3b534a")
    p.polygon([(35,40),(351,40),(351,49),(44,49),(44,205),(35,205)],"#23403b")
    p.polygon([(45,49),(351,49),(351,107),(141,146),(45,122)],"#435a4e")
    p.polygon([(35,205),(351,205),(351,194),(48,194)],"#304942")
    p.add_layer("Dust and missing teaspoon")
    rng=random.Random(29)
    for _ in range(1940):
        x,y=rng.randrange(44,350),rng.randrange(48,201)
        shade=rng.choices(["#d3b98794","#bca37969","#f4d8a975","#837f5891"],weights=(2,6,1,5))[0]
        radius=rng.choice([.45,.55,.62,.76,1.05])
        p.ellipse((x-radius,y-radius,x+radius,y+radius),shade)
    gap=path_at(SHAPE+HOLE,164,113,-12,1.025,.87)
    p.path(gap,"#213a35")
    p.path(path_at(SHAPE+HOLE,164,112.4,-12,1.01,.81),"#28463e")
    sheen=[("M",-87,-2),("C",-84,-17,-71,-22,-53,-22),("C",-38,-21,-29,-17,-23,-10)]
    p.path(path_at(sheen,164,113,-12,1.025,.87),outline="#d8c29392",width=1.6)
    p.add_layer("Desk lamp shadow")
    p.path(path_at(SHAPE,210,128,-9,1.05,.79),"#141e2b98")
    p.add_layer("Replacement spoon")
    p.ellipse((274,151,304,172),"#273a389a")
    p.path([("M",278,164),("C",278,154,287,149,300,154),("L",303,161),
            ("C",298,167,287,171,278,164),("Z",)],"#b69d78","#634c40",1)
    p.path(path_at(SHAPE,204,141,17,.96,.24),"#74574d",outline="#362d2b",width=2.7)
    p.path(path_at(SHAPE,204,140,17,.96,.22),"#cdb89b")
    shine=[("M",-88,-4),("C",-81,-18,-71,-20,-56,-20),
           ("C",-38,-20,-32,-15,-22,-7),("C",9,-4,59,-9,83,-9)]
    p.path(path_at(shine,204,140,17,.96,.24),outline="#fce7b8",width=1.65)
    p.path(path_at([("M",-83,4),("C",-69,15,-54,17,-35,9)],204,140,17,.96,.24),
           outline="#9c7563",width=1.0)
    p.add_layer("Label and glass")
    p.polygon([(51,174),(180,174),(183,194),(51,194)],"#132a27aa")
    p.rectangle((49,171,179,191),"#dfc798","#774a38",1.4)
    p.text(56,177,"WHERE THE TEASPOON WAS","#50392f")
    p.polygon([(44,52),(67,52),(45,78),(44,71)],"#99dad827")
    p.polygon([(73,52),(82,52),(44,99),(44,90)],"#99dad813")
    p.polygon([(328,193),(350,167),(350,176),(337,193)],"#c5e2cc14")
    rule((80,46),(336,46),"#9cb99372")
    return p

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    p=draw()
    first=out/"the-gap.png"
    project=out/"the-gap.gpaint"
    p.export(first);p.save(project)
    copy=Canvas.load(project)
    verify=out/"reopened.png"
    copy.export(verify)
    assert first.read_bytes()==verify.read_bytes()
    copy.active=next(i for i, layer in enumerate(copy.layers)
                     if layer["name"]=="Desk lamp shadow")
    copy.configure(visible=False)
    original,rest=p.render(),copy.render()
    changed=[(i%WIDTH,i//WIDTH) for i in range(WIDTH*HEIGHT)
             if original[4*i:4*i+4]!=rest[4*i:4*i+4]]
    assert changed and all(100<x<320 and 70<y<180 for x,y in changed)
    copy.export(out/"no-shadow.png")
    # The dust island is independent of the projected shadow.
    island=copy.sample(98,127,merged=True)
    assert island==p.sample(98,127,merged=True)
    assert island!=copy.sample(109,125,merged=True)
    print(f"Exact PNG on reopen; hiding the shadow changed {len(changed)} pixels, all inside the velvet.")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path)
    build(cli.parse_args().out)
