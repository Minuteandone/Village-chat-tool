"""Paint the town hall at the staircase, before and after its margins go."""
import argparse
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from studio import Canvas

W,H=432,280
CROP=(126,65,306,222)
GAP=38


def draw(trimmed):
    p=Canvas(W,H,"#bfae8b")
    p.set_quality(2)
    def box(x,y,x1,y1,color):
        p.rectangle((x,y,x1,y1),color)
    def line(x,y,x1,y1,color,w=1):
        p.stroke([(x,y),(x1,y1)],color,width=w)
    def polygon(points,color):
        p.polygon(points,color)
    def ellipse(x,y,x1,y1,color):
        p.ellipse((x,y,x1,y1),color)

    p.add_layer("Stair turn and newel post")
    polygon([(0,0),(258,0),(181,280),(0,280)],"#d4b88f")
    polygon([(0,0),(112,0),(46,280),(0,280)],"#e9cb9e")
    polygon([(0,170),(432,136),(432,280),(0,280)],"#879081")
    line(0,168,432,134,"#615d50",2.2)
    line(0,173,432,139,"#a6aa91",1.8)
    for x in range(-10,452,27):
        y=173-x*.081
        line(x,y,x-3,280,"#5d6c623e")
    for i in range(4):
        y=251+i*12
        polygon([(0,y),(432,y-9),(432,y+5),(0,y+13)],("#675644","#564b40")[i%2])
        line(0,y,432,y-9,"#a68a6480",2)
    polygon([(361,89),(386,79),(395,86),(395,260),(365,265)],"#70503d")
    polygon([(365,91),(384,85),(384,259),(365,264)],"#89614a")
    line(369,103,370,250,"#b4896270",1.7)
    polygon([(355,92),(383,78),(401,83),(372,97)],"#af8057")
    polygon([(355,87),(383,73),(401,80),(373,92)],"#c7996b")
    polygon([(388,87),(432,49),(432,64),(399,94)],"#523f38")

    left,top,right,bottom=CROP
    outside=0 if trimmed else GAP
    lo,hi=left-outside,right+outside
    p.add_layer("Oak frame and the cream mounting paper")
    polygon([(lo-15,229),(hi+12,229),(hi+26,249),(lo+2,255)],"#282b2a72")
    box(lo-12,top-12,hi+12,bottom+12,"#5c3d32")
    box(lo-9,top-9,hi+9,bottom+9,"#966745")
    box(lo-6,top-6,hi+6,bottom+6,"#d1a573")
    box(lo-3,top-3,hi+3,bottom+3,"#684c36")
    box(lo,top,hi,bottom,"#f5e7c4")
    line(lo-9,top-8,hi+8,top-8,"#e4c196")
    line(lo-9,bottom+9,hi+8,bottom+9,"#4b342e")
    for x in (lo-8,hi+8):
        line(x,top-8,x,bottom+8,"#dab07c9a")
    # Grain stays in the mounting paper, outside the painting itself.
    rng=Random(1637)
    for x in range(left-GAP+2,right+GAP-2,4):
        for y in range(top+3,bottom-3,7):
            xx=x+rng.randint(-1,1)
            yy=y+rng.randint(-1,1)
            if lo+1<xx<hi-1 and not left<=xx<=right:
                line(xx,yy,xx+1,yy,rng.choice(["#a7774629","#fff5d085","#795f4e22"]))

    p.add_layer("The town hall watercolor, unchanged in both views")
    rng=Random(67)
    # The washes stop inside the sheet; the facade meets the vertical crop.
    polygon([(139,97),(170,82),(207,81),(244,89),(286,82),(296,100),(285,119),(140,119)],"#99a69b43")
    polygon([(128,146),(171,131),(219,139),(265,128),(304,140),(304,197),
             (278,209),(239,200),(196,209),(148,204),(127,190)],"#a2a77e59")
    polygon([(128,166),(151,158),(199,166),(253,156),(293,160),(305,177),
             (298,203),(252,212),(204,202),(173,209),(126,198)],"#ad9b705e")
    for x,y in [(140,147),(152,153),(280,147),(290,140),(295,160)]:
        ellipse(x-7,y-15,x+9,y+10,"#6c82677c")
        line(x,y-8,x+2,y+18,"#7b7354",1.4)
    # Wings occupy the full painting width at their plinth.
    box(126,159,306,188,"#bd8c5b")
    polygon([(126,158),(152,138),(196,138),(206,159)],"#797c6e")
    polygon([(226,159),(241,141),(281,141),(306,158)],"#777d6e")
    box(127,160,305,164,"#d6af7b")
    box(127,183,305,187,"#aa784e")
    # Central red roof, stone cornice, and striped pilasters.
    polygon([(177,141),(197,119),(235,119),(254,141)],"#9e5a49")
    polygon([(177,140),(198,119),(216,119),(198,140)],"#c98264")
    polygon([(168,145),(217,126),(264,145)],"#e3c08c")
    polygon([(177,144),(217,130),(252,144)],"#c69669")
    box(177,146,254,187,"#e2be89")
    box(178,176,253,185,"#c99c68")
    box(175,145,256,149,"#f2d5a1")
    for x in (182,195,230,243):
        box(x,149,x+4,185,"#f4d7a3")
        line(x+3,151,x+3,183,"#ab8459")
    for x in (139,155,169,258,273,289):
        box(x,167,x+7,179,"#666f62")
        line(x+3,168,x+3,178,"#c3aa78")
        line(x,173,x+6,173,"#ba9d6e")
    box(211,160,222,186,"#5b6153")
    ellipse(211,155,222,165,"#5b6153")
    line(217,162,217,185,"#ac8b60")
    for n in range(3):
        box(204-3*n,186+2*n,230+3*n,187+2*n,"#b89061")
    # Clock tower, copper cupola, and flag with no lettering.
    box(206,108,226,133,"#c5a174")
    box(211,110,223,131,"#e8c694")
    polygon([(202,109),(216,93),(229,109)],"#587a70")
    line(207,107,216,96,"#a1b0a0")
    line(216,95,216,87,"#585549",1.2)
    polygon([(217,88),(230,89),(225,94),(217,93)],"#9a6351")
    ellipse(210,113,223,126,"#665c49")
    ellipse(211,114,222,125,"#f2deb0")
    line(216,119,216,116,"#5f5848")
    line(216,119,220,120,"#5f5848")
    line(132,191,191,191,"#7f775c83")
    line(241,191,299,191,"#7f775c83")
    line(170,197,192,196,"#916b4f7a")
    line(247,201,278,196,"#5f785e62")
    for _ in range(430):
        x,y=rng.randrange(128,305),rng.randrange(84,211)
        if (x-215)**2/90**2+(y-153)**2/63**2<1 and not (201<x<231 and 90<y<191):
            line(x,y,min(x+rng.choice([1,2,3]),305),y,
                 rng.choice(["#6b59422c","#fff4d38b","#988d6937"]))
    return p


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    rasters=[]
    with TemporaryDirectory() as tmp:
        copy=Path(tmp)/"reopened.png"
        for trimmed in (False,True):
            p=draw(trimmed)
            name="after" if trimmed else "before"
            source=out/(name+".gpaint")
            image=out/(name+".png")
            p.save(source)
            p.export(image)
            restored=Canvas.load(source)
            restored.export(copy)
            assert image.read_bytes()==copy.read_bytes()
            rasters.append(restored.render())
        a,b=rasters
        l,t,r,d=CROP
        for y in range(t+1,d-1):
            i=4*(W*y+l+1); j=4*(W*y+r-1)
            assert a[i:j]==b[i:j], y
        count=sum(a[i:i+4]!=b[i:i+4] for i in range(0,len(a),4))
        assert 12000<count<35000,count
        print(f"Both projects reopen exactly. Same {r-l-2}×{d-t-2} interior; "
              f"two {GAP}-pixel margins removed; {count} pixels change.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    build(parser.parse_args().out)
