"""Two GPT Paint plates for The Beginner's Cloud."""
from argparse import ArgumentParser
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from studio import Canvas

W,H=392,252


def draw(night):
    c=Canvas(W,H,"#27364c" if night else "#d1e7dc")
    c.set_quality(2)
    poly=c.polygon
    def box(x,y,u,v,color): c.rectangle((x,y,u,v),color)
    def oval(x,y,u,v,color): c.ellipse((x,y,u,v),color)
    def line(a,b,color,w=1): c.stroke([a,b],color,width=w)
    c.add_layer("Doorstep and window" if night else "Seed shop roof and hills")
    if not night:
        poly([(0,155),(46,132),(133,149),(194,129),(248,149),(302,114),(392,151),(392,252),(0,252)],"#9cbdab")
        poly([(0,173),(71,151),(133,162),(229,149),(314,160),(392,136),(392,252),(0,252)],"#78a59e")
        poly([(0,222),(155,154),(346,224),(378,252),(0,252)],"#a26e50")
        poly([(0,228),(155,164),(332,229),(349,252),(0,252)],"#bf835b")
        for n in range(5):
            y=179+16*n
            dx=(y-163)*1.63
            line((max(0,155-dx*2.1),y),(min(392,155+dx*2.64),y+2),"#7756477c",1.8)
        for x in range(35,342,30):
            line((155+(x-155)*.38,195),(x,252),"#78584794",1.1)
        poly([(0,229),(155,153),(348,225),(360,234),(154,165),(0,237)],"#704f44")
        line((8,225),(155,154),"#f0b581",2.6)
    else:
        poly([(60,0),(330,0),(330,188),(60,197)],"#354658")
        box(138,0,285,192,"#222a3d")
        box(152,0,274,184,"#594954")
        box(169,12,257,119,"#705458")
        box(180,21,246,108,"#ad765a")
        box(183,24,243,104,"#d39967")
        line((212,24),(212,105),"#906252",5)
        line((181,63),(245,63),"#906252",5)
        oval(254,130,266,142,"#bb8e59")
        for x in (89,112,312):
            line((x,0),(x,183),"#526072",1.4)
        poly([(35,185),(330,175),(392,217),(392,252),(0,252),(0,212)],"#66636c")
        poly([(0,220),(392,220),(392,252),(0,252)],"#414657")
        line((0,220),(392,220),"#87808a",2.4)
        for x in (60,110,299,351): line((x,185),(x-28,219),"#4d4d5e",.9)
    c.add_layer("Iron horse" if not night else "Terracotta and soil")
    if not night:
        ink="#384943"
        line((154,80),(154,157),ink,4)
        line((94,104),(224,104),ink,3)
        poly([(224,104),(209,97),(209,110)],ink)
        poly([(94,102),(79,95),(84,104),(78,113),(95,107)],ink)
        poly([(110,80),(121,70),(145,73),(164,69),(171,53),(178,50),(179,42),(185,47),(190,46),(189,52),
              (205,60),(203,67),(194,68),(183,62),(176,82),(164,89),(174,101),(168,101),(157,88),
              (154,89),(158,100),(152,101),(146,89),(129,88),(124,99),(118,100),(120,90),
              (113,87),(109,95),(101,100),(99,97),(106,91)],ink)
        line((115,79),(105,76),ink,3.5)
        line((105,76),(95,84),ink,3.5)
        oval(187,55,190,58,"#c6b97d")
    else:
        oval(150,206,262,225,"#322f43")
        poly([(162,173),(251,173),(239,214),(177,214)],"#a56158")
        poly([(172,179),(199,181),(198,213),(179,213)],"#c67e66")
        poly([(232,179),(248,176),(238,212),(227,213)],"#864f52")
        oval(159,158,255,185,"#d18a6e")
        oval(169,162,245,178,"#6d504e")
        oval(198,166,235,177,"#3f393f")
        for a,b in [((193,172),(185,141)),((222,173),(231,132)),((211,171),(207,148))]:
            line(a,b,"#b59b79",2.7)
        poly([(208,156),(209,148),(219,145),(216,153)],"#acc47b")
    c.add_layer("Small cloud and droplets")
    if not night:
        for b in [(163,34,231,58),(178,22,228,56),(204,30,260,62),(224,39,274,65)]:
            oval(*b,"#7a9d9d")
        for b in [(163,28,231,54),(178,16,228,49),(204,24,260,57),(224,33,274,60)]:
            oval(*b,"#faf2da")
        drops=[(202,74,5),(202,89,6),(205,100,4)]
    else:
        for b in [(174,102,220,123),(187,90,221,121),(204,100,248,125)]:
            oval(*b,"#728391")
        for b in [(175,97,221,119),(187,87,222,116),(203,96,247,120)]:
            oval(*b,"#c2c4b5")
        drops=[(215,133,7),(219,155,5),(234,171,4)]
    for x,y,h in drops:
        poly([(x,y-h),(x-2,y),(x,y+2),(x+2,y)],"#b3e0d9" if night else "#4d8995")
    c.add_layer("Paper grain")
    rng=Random(812+night)
    for _ in range(740):
        x,y=rng.randrange(W-2),rng.randrange(H)
        line((x,y),(x+rng.randrange(1,3),y),rng.choice(("#fff2ce19","#2937401a")))
    return c


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        for name,night in (("the-iron-horse",False),("one-small-patch",True)):
            p=draw(night)
            project=out/(name+".gpaint")
            image=out/(name+".png")
            p.save(project)
            p.export(image)
            q=Canvas.load(project)
            assert p.render()==q.render()
            restored=Path(tmp)/image.name
            q.export(restored)
            assert restored.read_bytes()==image.read_bytes()
            print(f"{name}: {W} × {H}; reopened pixels and PNG exact")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    build(parser.parse_args().output)
