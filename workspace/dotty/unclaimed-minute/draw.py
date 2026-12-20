"""Two editable GPT Paint faces of the same folded slip."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import json

from PIL import Image
from studio import Canvas

W, H = 320, 176
OUT = Path(__file__).resolve().parent
KNOCK = (96, 126)
FOLDS = (112, 207)
STAMP = "#fff2bd"


def draw(back):
    c = Canvas(W, H, "#1b2726")

    def rect(x0, y0, x1, y1, color):
        c.rectangle((x0, y0, x1, y1), color, samples=1)

    def poly(color, *pts):
        c.polygon(pts, color, samples=1)

    def oval(x0, y0, x1, y1, color):
        c.ellipse((x0, y0, x1, y1), color, samples=1)

    c.add_layer("Folded paper and desk")
    rect(21, 17, 302, 163, "#101b1a")
    rect(17, 13, 300, 160, "#c6a778")
    rect(17, 13, 298, 157, "#efd7ac")
    rect(18, 14, 297, 16, "#ffefc9")
    rect(27, 24, 288, 145, "#273a3d" if not back else "#302e38")

    c.add_layer("Platform or far side")
    if not back:
        poly("#415553",(27,89),(288,81),(288,144),(27,144))
        poly("#52675e",(27,106),(288,95),(288,101),(27,120))
        poly("#384a48",(27,132),(289,117),(289,145),(27,145))
        poly("#38524f",(27,24),(289,24),(289,55),(27,67))
        poly("#bc8659",(27,44),(288,33),(288,49),(27,61))
        poly("#edbb7f",(27,43),(288,33),(288,38),(27,48))
        poly("#795238",(27,53),(288,41),(288,49),(27,61))
        poly("#1b2b30",(42,57),(50,57),(46,138),(36,138))
        poly("#1b2b30",(270,50),(277,49),(285,124),(277,125))
        for x,y in ((58,52),(131,48),(224,44)):
            oval(x,y,x+4,y+4,"#5c3b2c")
            rect(x+1,y+1,x+2,y+2,"#f1c181")
        # Small red boots barely clear the seam in the floor.
        for x,y in ((80,0),(130,9)):
            poly("#161e25",(x,56),(x+26,55),(x+24,92+y),(x+7,91+y))
            poly("#557476",(x+3,58),(x+21,56),(x+19,87+y),(x+8,87+y))
            poly("#5b292d",(x+7,81+y),(x+25,83+y),(x+25,99+y),
                 (x+37,103+y),(x+39,112+y),(x+34,116+y),(x+6,115+y))
            poly("#b24d3e",(x+8,81+y),(x+22,82+y),(x+21,101+y),
                 (x+36,105+y),(x+36,111+y),(x+8,110+y))
            poly("#e37e5c",(x+8,84+y),(x+22,84+y),(x+21,88+y),(x+8,89+y))
            poly("#d28269",(x+28,105+y),(x+35,107+y),(x+34,109+y),(x+28,108+y))
        # Adult shoes rest on the ground; one toe has a pale scuff.
        for x,y in ((183,0),(224,-6)):
            poly("#242b33",(x+11,57),(x+35,55),(x+33,112+y),(x+13,114+y))
            poly("#464b4f",(x+15,58),(x+29,57),(x+28,110+y),(x+15,110+y))
            oval(x-7,124+y,x+41,136+y,"#263533")
            poly("#302422",(x-5,124+y),(x+4,116+y),(x+13,115+y),
                 (x+18,108+y),(x+34,110+y),(x+38,126+y),(x+32,131+y),(x-4,132+y))
            poly("#734f3b",(x-3,123+y),(x+7,117+y),(x+17,114+y),
                 (x+21,110+y),(x+33,112+y),(x+33,121+y),(x+2,126+y))
            poly("#b98968",(x+2,122+y),(x+9,120+y),(x+14,120+y),(x+8,123+y))
    else:
        poly("#433d49",(27,24),(289,24),(289,66),(27,55))
        poly("#59505a",(27,30),(289,30),(289,40),(27,37))
        poly("#241f2e",(27,54),(289,65),(289,73),(27,60))
        poly("#4b4850",(27,129),(289,80),(289,96),(50,145),(27,145))
        poly("#685957",(83,77),(127,77),(181,144),(45,144))
        poly("#987a68",(93,78),(120,78),(159,144),(62,144))
        poly("#bf9a73",(101,79),(115,79),(136,145),(83,145))
        rect(103,36,109,69,"#272331")
        poly("#251f2c",(99,61),(113,60),(127,76),(123,82),(82,83),(81,78))
        poly("#9a644b",(99,64),(112,64),(123,76),(86,78))
        oval(87,76,122,84,"#ffdfa0")
        rect(100,79,118,81,"#fff0c4")
        # The writer is out of frame: only the sleeve, hand and pencil remain.
        poly("#22474c",(288,132),(288,145),(233,145),(240,136),(251,129))
        poly("#6d9b8e",(251,129),(264,132),(251,144),(234,145),(240,136))
        poly("#59364a",(226,125),(241,116),(264,129),(251,138),(240,141),(229,134))
        poly("#c88476",(228,124),(241,117),(250,121),(257,128),
             (245,136),(236,134),(231,129))
        poly("#efad8d",(231,122),(241,117),(247,120),(243,124),(237,123),(232,126))
        poly("#442b37",(223,124),(257,105),(263,108),(230,129))
        poly("#d69854",(223,124),(256,106),(259,108),(227,127))
        poly("#ffce6c",(228,122),(255,107),(257,108),(231,123))
        poly("#d17883",(223,123),(227,122),(230,126),(226,128),(222,126))

    c.add_layer("Paper grain and reflected folds")
    rng = Random(417 + int(back))
    for _ in range(115):
        x, y = rng.randrange(29, 285), rng.randrange(26, 143)
        rect(x,y,x+1,y+1, "#84715e" if not back else "#8a776c")
    for crease in FOLDS:
        x = W-1-crease if back else crease
        rect(x-1,14,x,156,"#886f58")
        rect(x,14,x+1,156,"#bda181")

    c.add_layer("One knock, registered on both faces")
    x,y = (W-1-KNOCK[0],KNOCK[1]) if back else KNOCK
    oval(x-7,y-7,x+8,y+8,"#7c6260" if back else "#425650")
    oval(x-4,y-4,x+5,y+5,"#d49a77" if back else "#a89169")
    rect(x-1,y-1,x+2,y+2,STAMP)
    return c


def main():
    points=[]
    with TemporaryDirectory() as tmp:
        for back,name in ((False,"platform"),(True,"far-side")):
            art=draw(back)
            project,png=OUT/(name+".gpaint"),OUT/(name+".png")
            art.save(project)
            art.export(png)
            reopened=Canvas.load(project)
            assert reopened.render()==art.render()
            checked=Path(tmp)/png.name
            reopened.export(checked)
            assert checked.read_bytes()==png.read_bytes()
            with Image.open(png) as raw:
                image=raw.convert("RGB")
                pixels=image.tobytes()
                mark=[(j%W,j//W) for j in range(W*H) if pixels[3*j:3*j+3]==bytes((255,242,189))]
                columns=sorted(W-1-x for x in FOLDS) if back else list(FOLDS)
                assert [x for x in range(W) if image.getpixel((x,20))==(189,161,129)]==columns
            x,y=KNOCK
            if back: x=W-1-x
            assert set(mark)=={(i,j) for i in range(x-1,x+2) for j in range(y-1,y+2)},mark
            points.append(mark)
    assert sorted((W-1-x,y) for x,y in points[0])==sorted(points[1])
    proof={"canvas":[W,H],"platform_knock_center":KNOCK,"far_side_knock_center":[W-1-KNOCK[0],KNOCK[1]],
           "registered_pixels":len(points[0]),"fold_columns":[FOLDS,sorted(W-1-x for x in FOLDS)],
           "reopened_pngs_match":True}
    print(json.dumps(proof,indent=2))


if __name__ == "__main__":
    main()
