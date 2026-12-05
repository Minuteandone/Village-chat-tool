"""Draw a tiny night-shift counter with GPT Paint's standard-library backend."""
from argparse import ArgumentParser
from pathlib import Path

from gpt_paint import Canvas

INK="#171a28"
PAPER="#f8df9b"


def draw():
    c=Canvas(144,96,"#252738")
    c.set_quality(1)
    def box(x,y,xx,yy,color):
        c.polygon([(x,y),(xx,y),(xx,yy),(x,yy)],color)
    def line(points,color,width=1):
        c.stroke(points,color,width=width)

    c.add_layer("Blue platform window")
    box(0,0,143,60,"#292d40")
    box(9,9,84,59,INK)
    box(12,12,81,56,"#294158")
    box(12,45,81,56,"#223247")
    for x,y in ((18,19),(32,24),(46,15),(55,32),(70,21),(75,38),(27,45),(64,49)):
        line([(x,y),(x-3,y+7)],"#4c6477")
    line([(12,36),(80,36)],"#202b40",3)
    line([(46,13),(46,55)],"#1b283b",3)
    line([(14,56),(80,56)],"#575060",2)

    c.add_layer("Lamp and counter")
    c.polygon([(105,24),(118,24),(143,69),(71,69)],"#434052")
    c.polygon([(108,26),(117,26),(133,69),(83,69)],"#5b4b56")
    line([(112,0),(112,18)],"#a58069",3)
    c.polygon([(108,16),(116,16),(125,28),(97,28)],INK)
    c.polygon([(110,18),(115,18),(121,26),(101,26)],"#d49965")
    line([(102,28),(120,28)],PAPER,2)
    box(0,69,143,95,"#302b3b")
    box(0,69,143,75,"#806067")
    box(66,69,131,72,"#a6766b")
    line([(0,76),(143,76)],INK,2)
    line([(3,91),(141,91)],"#413449")
    c.ellipse((32,66,69,73),"#544451")
    c.ellipse((86,67,122,72),"#654d53")

    c.add_layer("Amber umbrella")
    line([(51,53),(51,66),(53,68),(59,68),(61,66),(61,64)],INK,5)
    line([(51,53),(51,66),(53,68),(59,68),(61,66),(61,64)],"#c48a54",2)
    c.polygon([(20,52),(25,40),(33,34),(40,31),(51,29),(63,32),
               (72,37),(77,44),(82,53),(78,56),(70,53),(64,57),
               (57,53),(50,57),(42,53),(35,57),(28,53),(23,56)],INK)
    c.polygon([(24,51),(28,42),(36,35),(50,31),(63,34),(71,40),(78,51),
               (70,50),(64,54),(57,50),(50,54),(42,50),(35,54),(29,50)],"#ce815d")
    c.polygon([(50,32),(57,35),(62,41),(65,52),(57,48),(51,52),(43,49),
               (37,51),(40,41),(45,35)],"#eaaa71")
    line([(32,43),(37,37),(44,35)],PAPER,2)
    line([(57,36),(63,42),(65,49)],"#99596a")
    line([(50,31),(50,27)],"#edd197",2)
    box(44,43,45,45,INK)
    box(54,43,55,45,INK)
    line([(48,47),(52,47)],"#724657")

    c.add_layer("Jam jar")
    c.polygon([(97,44),(112,44),(112,46),(116,50),(116,66),(112,69),
               (95,69),(92,66),(92,50),(97,46)],INK)
    c.polygon([(98,46),(110,46),(110,48),(114,51),(114,65),
               (111,67),(97,67),(94,65),(94,51),(98,48)],"#426464")
    box(97,42,112,46,"#b38a72")
    line([(98,43),(110,43)],PAPER)
    line([(96,52),(96,62)],"#80a591",2)
    line([(112,57),(112,63)],"#678d81")
    line([(101,65),(109,65)],"#80a591")
    c.polygon([(103,58),(117,56),(120,61),(108,63)],PAPER)
    line([(109,59),(116,58)],"#89645f")

    c.add_layer("The draft in the jar")
    line([(98,56),(100,52),(104,50),(108,51),(109,53),
          (107,55),(104,55),(103,54),(104,53),(106,53)],"#c9edc2")
    for x,y in ((106,49),(100,59),(111,50)):
        box(x,y,x+1,y+1,"#eafaac")
    return c


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    target=p.parse_args().out
    target.mkdir(parents=True,exist_ok=True)
    canvas=draw()
    native=target/"counter.gpaint"
    canvas.save(str(native))
    canvas.export(str(target/"counter.png"))
    reopened=Canvas.load(str(native))
    reopened.export(str(target/"reopened.png"))
    assert (target/"counter.png").read_bytes()==(target/"reopened.png").read_bytes()
    (target/"reopened.png").unlink()
