"""Paint the two addresses from Forecast for Number Seven in GPT Paint."""
import argparse
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from studio import Canvas

MARGIN = "#f6ead5"


def draw():
    c = Canvas(600, 320, MARGIN)
    def box(x1,y1,x2,y2,color):
        c.rectangle((x1,y1,x2,y2),color)
    def poly(points,color):
        c.polygon(points,color,samples=2)
    def line(points,color,width=1):
        c.stroke(points,color,width)
    def oval(x1,y1,x2,y2,color):
        c.ellipse((x1,y1,x2,y2),color,samples=2)

    c.add_layer("Paper and two skies")
    box(12,12,293,307,"#72798b")
    box(307,12,588,307,"#e2b890")
    poly([(13,166),(69,151),(127,164),(187,143),(244,153),
          (292,145),(292,306),(13,306)],"#5b6571")
    poly([(308,185),(384,151),(476,163),(587,130),(587,306),(308,306)],"#b89064")
    poly([(13,244),(292,225),(292,306),(13,306)],"#4d525d")
    poly([(308,245),(587,229),(587,306),(308,306)],"#d2a374")

    c.add_layer("Dry middle and wet foundation")
    poly([(62,202),(197,191),(267,244),(111,264)],"#363c4b")
    poly([(70,204),(195,194),(252,240),(115,255)],"#838076")
    poly([(74,208),(195,198),(246,239),(117,250)],"#999282")
    line([(62,202),(111,264),(267,244)],"#abb3bb",1.5)
    line([(111,264),(206,253),(267,244)],"#263848",3)
    for x,y,w in [(25,268,31),(95,276,61),(196,265,51),(43,233,23),(151,291,39),(240,282,29)]:
        oval(x,y,x+w,y+4,"#687a87")
        line([(x+5,y+1),(x+w-6,y+1)],"#a9bdc6")
    for x,y in [(63,202),(197,191),(267,244),(111,264)]:
        line([(x-11,y),(x+12,y)],"#aebcc6",1)
        line([(x-7,y+3),(x+8,y+3)],"#768c98",1)

    c.add_layer("Rain with no house around it")
    rng=Random(7)
    for x,ystart,ystop in [(63,108,200),(197,91,190),(266,138,241),(111,116,261)]:
        for _ in range(23):
            sx=x+rng.randint(-5,5)
            sy=rng.randint(ystart,ystop-5)
            line([(sx,sy),(sx-1,sy+rng.randint(3,10))],
                 rng.choice(["#aebcca","#bdced5","#8b9db1"]))
        line([(x+1,ystart+3),(x,ystop)],"#b8c6d0",1.2)
    for i in range(41):
        x=rng.randint(41,268)
        roof=max(55,103-abs(x-153)//3)
        y=rng.randint(roof-19,roof+14)
        line([(x,y),(x-3,y+rng.randint(3,7))],
             rng.choice(["#9ba9b9","#8698a9","#aab8c7"]))
    line([(77,102),(149,61),(214,96)],"#9ca8b7",1)
    for x,y in [(63,201),(197,190),(267,243),(111,263)]:
        for dx,dy in [(-6,-6),(6,-5),(2,-8)]:
            line([(x+dx/2,y+dy/2),(x+dx,y+dy)],"#c4d1d6",1)

    c.add_layer("Number Nineteen and freshly painted steps")
    poly([(355,224),(536,211),(575,251),(411,266)],"#a67551")
    poly([(371,99),(481,68),(556,96),(555,216),(372,233)],"#65584d")
    poly([(374,102),(470,82),(470,218),(374,229)],"#557d74")
    poly([(470,82),(553,100),(553,215),(470,218)],"#405e59")
    for y in range(115,222,12):
        line([(375,y+9),(469,y),(551,y+7)],"#6c8b7f",1)
    poly([(356,107),(409,43),(485,57),(567,101),(557,111),(483,76),(371,115)],"#403d45")
    poly([(356,107),(409,43),(485,57),(471,76),(408,61),(372,115)],"#694f4d")
    poly([(409,43),(485,57),(567,101),(483,76)],"#805b50")
    line([(357,108),(409,61),(473,76),(556,110)],"#d4c4a1",2)
    box(399,143,427,179,"#304749")
    box(401,145,425,176,"#ecc98f")
    line([(413,145),(413,176)],"#6e635a",2)
    line([(401,159),(426,159)],"#6e635a",2)
    poly([(480,137),(521,145),(521,221),(480,227)],"#354747")
    poly([(485,143),(516,149),(516,220),(485,224)],"#4d5b59")
    oval(510,189,514,193,"#ecd09a")
    poly([(467,226),(532,221),(542,229),(475,236)],"#e0b26d")
    poly([(475,236),(542,229),(542,235),(476,243)],"#865b4a")
    poly([(475,243),(542,235),(551,244),(483,251)],"#efc47d")
    poly([(483,251),(551,244),(551,251),(483,259)],"#986b50")
    poly([(483,259),(551,251),(562,259),(492,269)],"#efc47d")
    poly([(492,269),(562,259),(562,266),(492,278)],"#986b50")
    poly([(489,124),(506,126),(506,135),(489,133)],"#ead09c")
    line([(492,127),(492,131)],"#5c4e48")
    line([(500,132),(503,128),(498,128),(498,130),(503,130)],"#5c4e48")

    c.add_layer("Bread tin on the wet plot")
    oval(108,270,156,280,"#38434e")
    poly([(113,258),(150,256),(149,269),(118,274)],"#717881")
    oval(113,251,152,261,"#c6bda9")
    oval(117,253,148,259,"#919a98")
    line([(119,265),(143,263)],"#a7acaa")

    c.add_layer("Spoon and last drop")
    line([(471,80),(476,101),(474,115)],"#ecd7a4")
    line([(474,115),(468,132)],"#ddd7c5",2)
    oval(463,130,472,139,"#faf0d0")
    oval(465,131,470,136,"#c1b99b")
    oval(465,143,469,151,"#f6ebd6")
    line([(466,145),(466,148)],"#a6c3c4")
    return c


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    out=p.parse_args().output
    out.mkdir(parents=True,exist_ok=True)
    art=draw()
    project=out/"rain-and-steps.gpaint"
    picture=out/"rain-and-steps.png"
    art.save(project)
    art.region_preview(picture)
    with TemporaryDirectory() as tmp:
        proof=Path(tmp)/"reopened.png"
        Canvas.load(project).region_preview(proof)
        assert picture.read_bytes()==proof.read_bytes()
    print("The editable painting reopened to exactly the same PNG.")


if __name__=="__main__":
    main()
