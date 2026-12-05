"""Draw the other side of the platform in GPT Paint."""
from argparse import ArgumentParser
from pathlib import Path

from gpt_paint import Canvas

INK="#182234"


def draw():
    c=Canvas(144,96,"#282d42")
    c.set_quality(1)
    def poly(vertices,color):
        c.polygon(vertices,color)
    def box(x,y,xx,yy,color):
        poly([(x,y),(xx,y),(xx,yy),(x,yy)],color)
    def line(points,color,width=1):
        c.stroke(points,color,width=width)

    c.add_layer("Platform four")
    box(0,0,143,50,"#252a3d")
    box(10,6,113,46,INK)
    box(13,9,110,43,"#384e66")
    box(13,31,110,43,"#2c3c58")
    line([(69,9),(69,43)],"#26344d",4)
    line([(13,31),(110,31)],"#2e3e56",2)
    for x,y in [(19,14),(39,18),(57,13),(80,15),(98,25),(86,33),(26,33)]:
        line([(x,y),(x-3,y+6)],"#637789")
    box(118,10,136,27,"#283d53")
    line([(128,14),(123,20),(131,20)],"#dde7ca",2)
    line([(128,14),(128,24)],"#dde7ca",2)
    poly([(111,30),(143,39),(143,71),(129,61),(117,49)],"#31354b")

    c.add_layer("Tiles and puddle")
    box(0,50,143,95,"#32394f")
    for y in (53,63,78,94):
        line([(0,y),(143,y)],"#252c43")
    for x,xx in ((23,1),(48,33),(73,68),(98,104),(125,141)):
        line([(x,50),(xx,95)],"#262e45")
    poly([(32,68),(45,63),(65,61),(91,61),(114,66),(130,72),
          (129,80),(114,86),(85,91),(58,88),(38,84),(21,78),(23,73)],"#293f59")
    poly([(49,65),(82,63),(109,67),(120,72),(114,76),(83,80),
          (58,78),(32,77),(33,72)],"#34536d")
    line([(28,81),(41,84),(62,85)],"#547481")
    line([(110,69),(119,71),(127,75)],"#547481")
    line([(53,68),(62,66),(79,66)],"#739196")
    line([(90,87),(100,85),(111,85)],"#4c6c80")

    c.add_layer("Lost blue shoe")
    shape=[(53,58),(54,52),(60,50),(68,49),(70,43),
           (74,35),(83,36),(85,44),(92,42),(98,40),(103,44),
           (104,57),(100,62),(76,64),(57,63)]
    poly(shape,INK)
    poly([(56,57),(57,54),(68,52),(73,47),(76,38),(82,39),
          (85,48),(98,44),(101,47),(101,56),(96,60),(78,62),(58,61)],"#507fa0")
    poly([(57,56),(64,53),(73,51),(81,55),(76,58),(58,59)],"#75adc0")
    line([(59,60),(77,62),(95,60),(101,57)],"#b4aba3",2)
    line([(62,54),(68,56),(70,57)],"#f7dea5",3)
    line([(74,47),(84,49),(95,47)],"#28394f",2)

    c.add_layer("The shoe below")
    ghost=[(x-2,round(64+(63-y)*.7)) for x,y in shape]
    poly(ghost,"#293b5d")
    poly([(53,68),(55,73),(64,74),(73,77),(77,82),(83,81),
          (85,74),(97,77),(100,74),(99,69),(93,67),(70,66)],"#557393")
    line([(57,69),(66,68),(86,68),(98,70)],"#718b99")
    box(77,74,83,77,"#d2aa6f")
    box(79,75,81,76,"#395670")
    line([(95,77),(107,77),(113,79)],"#607f8e")
    line([(43,72),(52,71)],"#6b8d9b")
    return c


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    out=p.parse_args().out
    out.mkdir(parents=True,exist_ok=True)
    art=draw()
    art.save(out/"shoe.gpaint")
    art.export(out/"shoe.png")
    reopened=Canvas.load(out/"shoe.gpaint")
    reopened.export(out/"retry.png")
    assert (out/"retry.png").read_bytes()==(out/"shoe.png").read_bytes()
    (out/"retry.png").unlink()
    before=[reopened.sample(x,y,merged=True) for x,y in [(77,75),(65,55),(29,77)]]
    reopened.layers[-1]["visible"]=False
    after=[reopened.sample(x,y,merged=True) for x,y in [(77,75),(65,55),(29,77)]]
    assert before[0]!=after[0] and before[1:]==after[1:]
    print("The blue shoe and puddle stay when the reflected shoe is hidden.")
