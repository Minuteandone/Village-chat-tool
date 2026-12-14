"""Two layered GPT Paint illustrations for The Lighthouse Under the Rug."""
import argparse
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from studio import Canvas

W,H=432,270
PLATES=("the-white-cliff","a-light-below")


def draw(lit):
    c=Canvas(W,H,"#c7bdab")
    c.set_quality(2)
    p=c.polygon
    def box(a,b,d,e,color): c.rectangle((a,b,d,e),color)
    def oval(a,b,d,e,color): c.ellipse((a,b,d,e),color)
    def line(points,color,width=1): c.stroke(points,color,width=width)

    c.add_layer("Floor and white baseboard")
    p([(0,50),(432,22),(432,149),(0,161)],"#e3d9c4")
    p([(0,64),(432,42),(432,58),(0,78)],"#f6edd6")
    p([(0,129),(432,117),(432,152),(0,164)],"#c5b9a2")
    line([(0,148),(432,135)],"#aea694",1.4)
    p([(0,158),(432,147),(432,270),(0,270)],"#a5846c")
    p([(0,198),(432,176),(432,270),(0,270)],"#ad8c6d")
    for a,b in [(52,128),(143,182),(232,271),(309,351),(383,409)]:
        line([(a,159),(b,270)],"#72574787",1.5)
        line([(a+2,160),(b+2,269)],"#d0a48a73",1)
    line([(0,163),(432,151)],"#726c62",2.4)
    rng=Random(2408)
    for _ in range(420):
        x=rng.randrange(W-6); y=rng.randrange(H)
        line([(x,y),(x+rng.randrange(1,6),y)],rng.choice(("#fff1c01b","#3e30221d")),1)

    c.add_layer("Wet shadow under the rug")
    p([(0,116),(82,116),(153,109),(196,134),(211,165),(201,192),(88,209),(0,207)],"#403e39")
    p([(0,146),(120,152),(181,150),(206,167),(200,183),(126,195),(0,194)],"#26393a")
    p([(0,181),(85,178),(180,172),(209,173),(206,186),(138,198),(0,202)],"#465653")
    for a,b,y in [(21,75,192),(105,165,187),(155,204,180),(0,42,198)]:
        line([(a,y),(b,y-3)],"#7e8d79",1.4)

    c.add_layer("Woven runner and curled fringe")
    p([(0,12),(74,42),(124,73),(157,88),(181,88),(202,103),(214,129),(207,151),
       (195,157),(182,146),(176,124),(152,123),(94,152),(0,170)],"#95634d")
    p([(0,48),(52,64),(109,91),(149,97),(179,92),(196,99),(206,121),(204,135),
       (192,121),(178,111),(151,108),(99,129),(0,153)],"#bc8561")
    p([(0,122),(87,109),(139,94),(160,91),(180,92),(197,99),(204,110),(203,117),
       (190,106),(179,102),(150,104),(97,122),(0,139)],"#476d56")
    line([(0,132),(86,115),(151,100),(177,98),(199,108)],"#93aa71",2.2)
    line([(0,54),(52,71),(109,98),(150,103)],"#d49a70",1.5)
    for i in range(9):
        x=45+13*i; y=int(164-.23*x)
        line([(x,y),(x+7,y+8),(x+3,y+18)],"#6f5041",3.1)
        line([(x-1,y),(x+6,y+8),(x+2,y+15)],"#bb9264",1.25)
    for i in range(9):
        x=180+i*3; y=139+abs(4-i)
        line([(x,y),(x+4,y+11+i*.45),(x+1,y+22+i*.4)],"#6c5747",2.6)
        line([(x-1,y),(x+3,y+11+i*.45),(x,y+19+i*.4)],"#c99f7a",1.1)
    for i in range(88):
        x=rng.randrange(4,172); y=rng.randrange(105-max(0,135-x)//3,128-x//13)
        if y<127-x//10:
            line([(x,y),(x+3,y-1)],rng.choice(("#f1c38955","#5534274b")),1)

    c.add_layer("Saucer and bridge")
    oval(230,189,425,247,"#735e51")
    oval(231,183,422,240,"#d5d0bd")
    oval(244,189,408,227,"#ede2c7")
    oval(259,194,392,222,"#b9b1a0" if not lit else "#6c8c81")
    oval(274,198,377,219,"#c7bda8" if not lit else "#739789")
    line([(257,231),(312,236),(373,231)],"#f3e8cf",1.7)
    if lit:
        p([(170,179),(185,168),(199,166),(208,175),(263,200),(268,204),(263,208),(199,186),(185,193),(171,190)],"#746e64")
        p([(169,176),(184,166),(198,164),(207,173),(261,198),(265,202),(258,204),(197,183),(184,190),(170,187)],"#b6b9ad")
        line([(171,178),(183,170),(197,169),(234,188),(260,201)],"#e8d9b7",1.4)

    c.add_layer("Boat and deckhand")
    dx=37 if lit else 0
    def move(points): return [(x+dx,y) for x,y in points]
    p(move([(110,183),(132,181),(167,181),(190,176),(183,194),(131,197)]),"#392f2b")
    p(move([(116,183),(166,184),(185,179),(178,189),(132,195)]),"#6c4537")
    line(move([(123,185),(164,186),(184,180)]),"#d3aa6d",2)
    line(move([(143,182),(143,152)]),"#a87b55",2.5)
    p(move([(143,153),(153,156),(143,161)]),"#dbc495")
    p(move([(158,172),(166,166),(173,172),(177,184),(157,184)]),"#a86b49")
    oval(160+dx,160,170+dx,171,"#ecc493")
    line(move([(158,161),(170,160)]),"#653f35",2.3)
    line(move([(172,174),(178,178)]),"#c78d5c",2)
    if not lit:
        line([(184,181),(197,139)],"#ac8a66",2)
        line([(191,182),(204,142)],"#ac8a66",2)
        for j in range(5):
            x=187+j*2; y=176-j*7
            line([(x,y),(x+7,y+2)],"#bf9b75",1.1)
    else:
        line([(214,181),(231,189),(244,192)],"#494f43",1.2)

    c.add_layer("Sideways red rook")
    if lit:
        oval(309,156,423,178,"#665446")
        p([(309,133),(319,133),(319,139),(327,139),(327,131),(334,132),(339,139),
           (377,145),(386,142),(407,148),(409,168),(392,172),(379,164),(337,157),
           (330,164),(320,162),(319,155),(310,155)],"#703934")
        p([(311,132),(319,132),(319,139),(328,139),(328,131),(335,131),(340,138),
           (376,144),(388,140),(408,146),(407,158),(393,163),(378,155),(338,150),
           (331,157),(320,155),(318,149),(309,149)],"#a75547")
        line([(340,141),(375,148),(386,145),(401,149)],"#ca7460",1.7)
        oval(309,142,315,148,"#d8f5ac")

    c.add_layer("Beam and water reflection")
    if lit:
        p([(311,143),(310,148),(176,177),(167,169)],"#b7ec8d49")
        p([(310,144),(309,147),(183,174),(176,171)],"#cff1998c")
        p([(309,147),(305,149),(201,170),(191,170)],"#e5f6ae9f")
        line([(268,201),(282,206),(303,207),(324,204)],"#bce2a3",2.2)
        line([(280,212),(301,215),(314,214)],"#d8f0b5",1.1)
        line([(202,165),(206,168),(211,172)],"#ead698",1.3)
    return c


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        for i,name in enumerate(PLATES):
            canvas=draw(bool(i))
            project=args.output/(name+".gpaint")
            png=args.output/(name+".png")
            canvas.save(project)
            canvas.export(png)
            reopened=Canvas.load(project)
            assert canvas.render()==reopened.render()
            check=Path(tmp)/png.name
            reopened.export(check)
            assert check.read_bytes()==png.read_bytes()
            if i:
                before=reopened.render()
                reopened.configure(visible=False)
                assert before!=reopened.render(),"beam layer must visibly toggle"
                reopened.export(args.output/"a-light-below-unlit.png")
            print(f"{name}: {W}×{H}, editable project and exact reopening")


if __name__=="__main__":
    main()
