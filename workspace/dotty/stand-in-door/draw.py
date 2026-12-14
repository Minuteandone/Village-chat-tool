"""Two views of one set door, painted in GPT Paint."""
import argparse
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from studio import Canvas

W,H=432,276


def draw(wing):
    p=Canvas(W,H,"#262321" if wing else "#533b36")
    p.set_quality(2)
    def box(a,b,c,d,color): p.rectangle((a,b,c,d),color)
    def dot(a,b,c,d,color): p.ellipse((a,b,c,d),color)
    def line(a,b,color,width=1): p.stroke([a,b],color,width=width)
    poly=p.polygon

    p.add_layer("The wing" if wing else "Painted hall and lights")
    if not wing:
        box(35,18,399,214,"#b18361")
        for x in range(39,397,13):
            box(x,20,x+3,216,"#d5a47845")
        poly([(0,212),(432,208),(432,276),(0,276)],"#805d47")
        for j in range(6):
            y=216+9*j
            line((0,y),(432,y+3),"#55403082",1.4)
        for x in range(-20,500,67):
            line((x,217),(218+(x-218)*1.6,276),"#5d43316a",1.5)
        poly([(85,217),(253,214),(345,277),(18,276)],"#f4c17b47")
        box(41,189,391,209,"#654f42")
        line((41,189),(391,189),"#e0b483",2)
        box(61,49,114,118,"#674e3d")
        box(66,53,109,114,"#ecc58e")
        poly([(70,93),(84,68),(97,84),(105,77),(105,108),(70,108)],"#8e8e69")
        line((65,112),(110,112),"#72513e",1.8)
        for x in (20,32,405,418):
            line((x,0),(x+2,219),"#6f45488a",3.5)
        poly([(0,0),(49,0),(34,204),(16,231),(0,233)],"#542e37")
        poly([(391,0),(432,0),(432,234),(405,219)],"#542e37")
        poly([(0,0),(432,0),(432,18),(351,15),(219,21),(66,16),(0,20)],"#482a31")
    else:
        poly([(0,179),(432,164),(432,276),(0,276)],"#493c34")
        for y in range(185,269,13):
            line((0,y),(432,y-12),"#171d21",1.25)
        for x in range(29,431,57):
            line((x,180),(215+(x-215)*1.38,276),"#2e2927",1.25)
        poly([(0,237),(106,207),(211,219),(142,276),(0,276)],"#a6775555")
        box(0,0,53,183,"#423632")
        box(56,0,95,179,"#504035")
        for y in range(15,176,25):
            line((0,y),(98,y-4),"#241f1e",1.2)
        poly([(355,0),(432,0),(432,245),(366,234)],"#171e22")
        for x in (380,393,406,421):
            line((x,0),(x+2,239),"#39404564",2.5)
        for x,y in [(29,187),(43,195),(13,202)]:
            poly([(x,y),(x+11,y-3),(x+15,y-1),(x+4,y+3)],"#d0a46e75")

    p.add_layer("Door face and trim" if not wing else "Plywood, battens and screw holes")
    if not wing:
        poly([(143,215),(282,215),(330,241),(151,235)],"#312b2767")
        box(138,32,292,221,"#72553e")
        box(143,37,288,221,"#d2ae7c")
        box(151,44,279,219,"#354f41")
        box(156,48,274,219,"#50674a")
        line((155,48),(273,48),"#a29f6d",1.5)
        for x0,y0,x1,y1 in [(167,61,263,125),(167,135,263,205)]:
            box(x0,y0,x1,y1,"#365043")
            box(x0+3,y0+3,x1-3,y1-4,"#a3a374")
            box(x0+5,y0+5,x1-5,y1-5,"#637754")
            box(x0+9,y0+9,x1-9,y1-9,"#556c50")
            line((x0+6,y1-5),(x1-5,y1-5),"#b2a87b",1.5)
        dot(258,126,270,138,"#2f4134")
        dot(259,125,268,134,"#b7864f")
        dot(260,126,264,130,"#f3cf86")
        poly([(151,215),(160,215),(157,220),(151,220)],"#c6a06b")
    else:
        poly([(84,41),(284,27),(319,241),(108,225)],"#2b2725")
        poly([(91,45),(275,34),(307,229),(115,217)],"#9c7954")
        poly([(98,47),(268,37),(299,222),(118,212)],"#b48b5e")
        for a,b in [((99,72),(271,59)),((104,103),(276,92)),((109,147),(285,140)),((113,189),(291,183))]:
            line(a,b,"#8d684b76",1.4)
        poly([(95,55),(271,44),(274,58),(97,70)],"#ceaa77")
        poly([(108,194),(291,186),(294,201),(110,209)],"#c5a06e")
        poly([(108,186),(253,56),(266,64),(118,201)],"#c9a372")
        line((109,187),(255,58),"#f0cf93",1.3)
        for x,y in [(108,63),(257,51),(123,194),(278,193),(149,157),(207,107)]:
            dot(x-2,y-2,x+2,y+2,"#624b39")
            line((x-1,y),(x+1,y),"#ad916a")
        poly([(299,197),(312,197),(319,210),(307,216),(301,211)],"#84654c")
        poly([(299,206),(307,203),(316,211),(314,218),(306,220),(302,218)],"#c9a773")
        for x,y in [(302,210),(307,214),(308,208),(313,212),(303,216)]:
            dot(x-1,y-1,x+2,y+2,"#594638")
        line((302,175),(310,216),"#c89e69",1.55)

    p.add_layer("Hands and blue tape" if wing else "Spotlight dust")
    if wing:
        poly([(432,106),(375,106),(336,122),(329,138),(354,147),(432,132)],"#35424a")
        poly([(348,120),(328,119),(318,112),(307,113),(305,119),(318,129),(311,129),
              (295,118),(290,121),(299,136),(314,142),(339,140)],"#cb9572")
        line((304,127),(316,135),"#9c6e57",1.6)
        line((319,114),(328,120),"#e4b993",1.5)
        poly([(349,117),(363,113),(369,141),(350,144)],"#52616a")
        poly([(376,230),(363,252),(365,261),(401,257),(403,250),(397,230)],"#3b4952")
        poly([(366,251),(349,258),(344,263),(350,267),(379,267),(390,260),(386,252)],"#c68d69")
        for i in range(3): line((352+4*i,261),(352+4*i,265),"#9d6650")
        poly([(278,251),(330,245),(338,251),(283,257)],"#487d9e")
        line((286,254),(331,248),"#90bac0",1.4)
    rng=Random(88 if wing else 87)
    for _ in range(2300):
        x,y=rng.randrange(2,W-2),rng.randrange(2,H-2)
        line((x,y),(x+rng.randrange(1,3),y),rng.choice(("#1a202017","#fff0cb20","#fff5da13")))
    return p


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        for name,wing in (("from-the-seats",False),("from-the-wing",True)):
            p=draw(wing)
            project=out/(name+".gpaint")
            image=out/(name+".png")
            p.save(project)
            p.export(image)
            reloaded=Canvas.load(project)
            assert p.render()==reloaded.render()
            restored=Path(tmp)/image.name
            reloaded.export(restored)
            assert restored.read_bytes()==image.read_bytes()
            print(f"{name}: {W} × {H}; reopened pixels and PNG match exactly.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    build(parser.parse_args().output)
