"""Draw Gobo in GPT Paint. Run with GPT-paint on PYTHONPATH."""
from pathlib import Path
import argparse
from gpt_paint import Canvas

INK = "#211b31"
WARM = "#e8b969"
PALE = "#f9e0a0"

def draw():
    c = Canvas(112, 82, "#242137")
    c.set_quality(1)
    def layer(name):
        c.add_layer(name)
    def poly(coords, color):
        c.polygon(coords, color)
    def oval(box, color):
        c.ellipse(box, color)
    def stroke(points, color, width=1):
        c.stroke(points, color, width=width)
    layer("Cones of light")
    poly([(55,1),(75,1),(107,65),(13,65)],"#2e2a45")
    poly([(55,7),(70,7),(89,65),(33,65)],"#35314b")
    oval((19,65,93,76),"#2b293f")
    oval((27,67,85,74),"#3e3553")
    poly([(45,7),(80,7),(76,14),(49,14)],"#161625")
    stroke([(52,14),(72,14)],"#9d7556",2)
    layer("Left gel wing")
    poly([(54,34),(47,22),(36,17),(25,19),(19,27),(19,40),(25,54),(33,60),(42,61),(57,52)],INK)
    poly([(52,35),(45,24),(36,20),(27,22),(22,29),(22,39),(27,51),(34,55),(41,57),(54,50)],"#bc698e")
    poly([(24,28),(31,23),(38,23),(43,28),(45,33),(38,37),(31,38),(26,35)],"#e493a9")
    poly([(26,43),(35,42),(46,36),(51,40),(48,48),(42,53),(35,54),(29,49)],"#7b4d7d")
    stroke([(27,45),(37,46),(46,42)],"#f1aeaa")
    layer("Right gel wing")
    poly([(59,34),(66,23),(76,17),(89,19),(95,28),(95,39),(89,53),(80,59),(71,61),(55,51)],INK)
    poly([(61,35),(68,25),(76,20),(86,22),(92,29),(92,39),(86,51),(78,56),(70,57),(59,50)],"#699d9a")
    poly([(90,28),(84,23),(76,23),(70,28),(68,33),(75,37),(82,38),(87,35)],"#a2cead")
    poly([(87,43),(78,42),(68,36),(63,40),(66,48),(73,53),(80,54),(85,49)],"#446d82")
    stroke([(86,45),(77,46),(68,42)],"#c5ddae")
    layer("Body and boots")
    poly([(49,43),(62,43),(68,49),(68,57),(63,64),(59,65),(58,69),(48,69),(47,65),(46,60),(43,56),(43,49)],INK)
    poly([(46,49),(50,45),(61,45),(65,49),(64,55),(60,61),(57,64),(51,64),(47,59),(46,56)],"#905375")
    oval((47,48,64,58),"#bf7b90")
    stroke([(48,57),(53,55),(62,57)],"#6d426e")
    stroke([(49,66),(53,67)],WARM,2)
    stroke([(59,64),(62,65)],WARM,2)
    layer("Head and antennae")
    stroke([(50,34),(47,28),(42,24),(41,20)],INK,3)
    stroke([(60,34),(65,27),(71,24),(73,20)],INK,3)
    oval((39,18,44,23),PALE)
    oval((71,18,76,23),PALE)
    oval((44,30,67,51),INK)
    oval((47,32,64,47),WARM)
    oval((48,34,63,43),PALE)
    oval((49,37,53,42),INK)
    oval((57,37,61,42),INK)
    stroke([(54,44),(57,44)],"#80566a")
    layer("Floating dust")
    for x,y,s,k in [(15,24,2,"#ab858b"),(98,49,1,"#5f817f"),
                    (18,54,1,"#c2948e"),(98,17,2,WARM),(29,12,1,"#8b717f"),
                    (16,65,1,"#8c737f"),(94,64,2,"#7a9493"),(79,8,1,PALE)]:
        poly([(x,y-s),(x+s,y),(x,y+s),(x-s,y)],k)
    return c

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    out=p.parse_args().out
    out.mkdir(parents=True,exist_ok=True)
    canvas=draw()
    canvas.save(str(out/"gobo.gpaint"))
    canvas.export(str(out/"gobo.png"))
