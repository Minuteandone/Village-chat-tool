"""The suspended second: an editable GPT Paint illustration for The Hold."""
import argparse
from pathlib import Path
from gpt_paint import Canvas


def paint():
    c = Canvas(160, 100, "#101926")
    c.set_quality(1)
    def poly(points, color):
        c.polygon(points, color)
    def box(x, y, w, h, color):
        poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],color)
    def line(points, color, width=1):
        c.stroke(points, color, width=width)
    def oval(bounds, color):
        c.ellipse(bounds, color)

    c.add_layer("Stage and wings")
    poly([(44,0),(141,0),(160,75),(7,75)],"#263143")
    poly([(67,0),(121,0),(149,74),(28,74)],"#313b49")
    box(0,75,160,25,"#1c2634")
    poly([(18,75),(151,75),(160,88),(12,91)],"#2c3542")
    for row,col in [(79,"#34404b"),(85,"#3b4550"),(93,"#25313f")]:
        line([(0,row),(160,row-2)],col)
    poly([(0,0),(29,0),(26,14),(23,21),(23,66),(30,77),(0,82)],"#142031")
    line([(8,1),(12,16),(9,47),(10,75)],"#233146",4)
    poly([(146,0),(160,0),(160,80),(147,74),(150,57),(153,28)],"#152032")
    oval((29,79,78,88),"#182431")
    oval((93,78,149,88),"#182431")

    c.add_layer("Tick")
    ink="#182132"
    line([(52,68),(51,75),(60,77)],ink,6)
    line([(51,72),(53,76),(61,76)],"#d77c6a",3)
    oval((57,74,65,79),"#f4ad81")
    oval((33,30,73,71),ink)
    oval((36,32,71,68),"#d78270")
    oval((38,34,69,63),"#fab28b")
    oval((41,36,66,60),"#f8d698")
    oval((44,38,63,57),"#eebc84")
    line([(53,40),(53,43)],"#845364")
    line([(60,44),(58,46)],"#845364")
    line([(47,46),(45,45)],"#845364")
    line([(53,49),(57,42)],"#713e55",2)
    oval((51,47,55,52),"#713e55")
    line([(46,56),(48,57)],ink,2)
    line([(59,56),(57,57)],ink,2)
    line([(52,60),(56,60)],"#8e5360")
    poly([(45,26),(60,26),(62,31),(44,31)],ink)
    poly([(47,27),(58,27),(59,30),(46,30)],"#e2aa85")

    c.add_layer("Puffling")
    poly([(97,53),(120,49),(131,55),(131,75),(108,82),(94,75)],ink)
    poly([(100,55),(119,51),(129,57),(129,72),(108,79),(97,73)],"#428c89")
    poly([(99,56),(106,56),(111,61),(108,76),(97,72)],"#9cd6b6")
    poly([(118,53),(127,56),(127,72),(118,75)],"#b1dfba")
    for x in (110,114,118,122):
        line([(x,57),(x-2,67),(x-1,75)],"#265d63",2)
        line([(x+1,59),(x-1,68),(x,74)],"#65aaa0")
    oval((99,60,102,64),"#223346")
    oval((104,61,107,65),"#223346")
    line([(101,68),(104,68)],"#426b6c")
    line([(129,63),(136,66),(136,72),(131,73)],ink,4)
    line([(129,63),(135,66),(135,71)],"#81b3a3",2)
    line([(95,64),(90,67),(90,71)],"#a0cab4",3)
    line([(108,78),(107,82),(102,83)],ink,3)
    line([(124,75),(125,81),(129,82)],ink,3)

    c.add_layer("Loose silver tape")
    poly([(132,82),(137,78),(147,80),(143,83)],"#636f83")
    line([(140,80),(136,78),(138,75),(141,72),(140,68),(137,67),(135,68)],"#b4c1c8",2)
    line([(140,68),(139,70),(137,70)],"#f5dcae")

    c.add_layer("Booth light and suspended dust")
    poly([(93,13),(134,13),(134,27),(93,27)],"#1a2536")
    box(96,16,34,7,"#574e70")
    box(99,18,5,3,"#cc97a9")
    box(109,18,5,3,"#ad8eb8")
    box(118,18,8,3,"#cc97a9")
    for x,y in [(82,32),(73,50),(93,42),(84,66),(138,49),(30,63),(113,34)]:
        oval((x,y,x+1,y+1),"#888693")
    return c


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, nargs="?", default=Path("out"))
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    canvas = paint()
    art = out/"the-hold.gpaint"
    image = out/"the-hold.png"
    canvas.save(str(art))
    canvas.export(str(image))
    reopened = out/"reopened.png"
    Canvas.load(str(art)).export(str(reopened))
    assert image.read_bytes() == reopened.read_bytes()
    reopened.unlink()
