"""Draw the library's good window as editable layers in GPT Paint."""
import argparse
from pathlib import Path
import random
from studio import Canvas

W, H = 336, 224
MOON = (166, 81)
FISH_EXTENT = (104, 167, 242, 209)


def draw():
    p=Canvas(W,H,"#10192c")
    p.set_quality(2)
    rng=random.Random(82)
    def line(a,b,color,w=1):
        p.stroke([a,b],color,width=w)
    def brick(x,y,t):
        line((x,y),(x+24,y),t)
        line((x+10,y),(x+10,y+5),t)

    p.add_layer("Library facade and street snow")
    p.polygon([(0,33),(27,23),(310,23),(336,32),(336,158),(0,171)],"#263a53")
    p.polygon([(0,35),(27,23),(310,23),(336,32),(312,35),(0,40)],"#475c70")
    p.rectangle((0,37,336,41),"#16243a")
    p.rectangle((0,42,336,45),"#59667a")
    p.rectangle((0,45,336,49),"#31465e")
    p.rectangle((0,130,336,136),"#192c43")
    p.rectangle((0,137,336,145),"#465969")
    for y in (53,64,77,92,104,117,125):
        for x in (0,93,228,315):
            if rng.random()<.81:
                brick(x+rng.randint(-8,6),y,rng.choice(["#405367","#384b62","#536077"]))
    for i,(x,w,shade) in enumerate([(24,65,"#1b2d41"),(117,100,"#142943"),(246,65,"#1a2a40")]):
        p.rectangle((x-4,55,x+w+4,131),"#111d32")
        p.rectangle((x,58,x+w,124),"#687483")
        p.rectangle((x+3,61,x+w-3,121),shade)
        for k in range(7):
            start=x+7+k*8
            if start<x+w-11:
                p.rectangle((start,111,start+4,118),"#263e56")
        p.polygon([(x+4,64),(x+21,64),(x+4,83)],"#91adc52d")
        p.polygon([(x+w-4,94),(x+w-4,108),(x+w-23,121),(x+w-28,121)],"#adc6d322")
        p.rectangle((x-7,123,x+w+7,129),"#72808a")
        line((x-4,126),(x+w+3,126),"#adb9b975")
        if i != 1:
            mid=x+w//2
            p.rectangle((mid-1,59,mid+1,122),"#5c6c7f")
            p.rectangle((x+1,89,x+w-1,91),"#5c6c7f")
    p.polygon([(0,157),(26,154),(54,155),(103,148),(150,151),(184,145),
               (241,148),(273,141),(309,145),(336,140),(336,224),(0,224)],"#879ba9")
    p.polygon([(0,190),(36,187),(62,191),(93,180),(128,182),(116,196),(64,204),
               (46,219),(0,221)],"#adbfc5")
    p.polygon([(336,166),(308,165),(289,169),(273,167),(282,172),(321,176),(336,174)],"#b3c1c6")
    p.polygon([(112,167),(218,156),(271,224),(67,224)],"#374b64")
    p.polygon([(98,188),(173,177),(229,171),(247,197),(223,205),(146,214),(80,218)],"#42596f")
    p.polygon([(115,176),(216,163),(224,172),(108,184)],"#4b6173")
    for _ in range(850):
        x,y=rng.randrange(W),rng.randrange(149,H)
        if not (76<x<263 and 173<y):
            shade=rng.choice(("#566a7c47","#dbe2de82","#a7bedf52"))
            line((x,y),(min(x+rng.choice([1,1,2,3]),335),y),shade)
    for i in range(6):
        x,y=280+i*7,161+i*8
        p.ellipse((x-3,y-1,x+3,y+1),"#546b7c8e")
        p.ellipse((x-11,y+6,x-6,y+8),"#64788c9a")

    p.add_layer("Tin moon in the center window")
    mx,my=MOON
    p.ellipse((mx-19,my-19,mx+19,my+19),"#82b2c91d")
    p.ellipse((mx-14,my-14,mx+14,my+14),"#bde4e58b")
    p.ellipse((mx-11,my-11,mx+11,my+11),"#fff2c9")
    p.path([("M",mx-7,my+6),("C",mx-4,my+10,mx+5,my+10,mx+9,my+4)],
           outline="#b7bdad",width=1.6)
    line((mx-6,my-6),(mx-2,my-9),"#fffbe3",1.25)
    p.rectangle((128,113,146,119),"#203a52")
    p.rectangle((185,114,200,118),"#2f4b60")
    line((129,112),(146,112),"#7c9bac89")
    p.polygon([(131,66),(139,65),(130,92),(126,104)],"#9fbbcf37")
    p.polygon([(195,66),(199,65),(187,92),(185,92)],"#8db4d225")

    p.add_layer("Tin fish and their wire feet")
    def fish(cx,cy,direction,scale,base,light):
        def coords(seq):
            return [(cx+direction*x*scale,cy+y*scale) for x,y in seq]
        line((cx,cy+2),(cx-2,cy+17*scale),"#162b3e",1.7)
        line((cx-2,cy+17*scale),(cx+10,cy+17*scale),"#263b52",1.1)
        p.polygon(coords([(-21,-7),(-12,-4),(-4,-8),(7,-7),(16,-3),(20,0),
                          (13,4),(5,6),(-6,5),(-12,2),(-21,7),(-19,0)]),base,"#243e54",1.2)
        p.polygon(coords([(-12,-3),(3,-6),(12,-4),(17,-1),(5,-2),(-6,1)]),light)
        line(*coords([(-5,3),(8,3)]),"#52738a",1.05)
        xx,yy=coords([(11,-2)])[0]
        p.ellipse((xx-1,yy-1,xx+1,yy+1),"#263d52")
    fish(142,180,1,1.18,"#87a0a7","#d8ded2")
    fish(216,192,-1,.65,"#91aab2","#e4dbb9")
    return p


def hide_check(p, name, extent):
    baseline=p.render()
    p.active=next(i for i,l in enumerate(p.layers) if l["name"]==name)
    p.configure(visible=False)
    changed=p.render()
    coords=[(i % W,i // W) for i in range(W*H)
            if baseline[4*i:4*i+4]!=changed[4*i:4*i+4]]
    p.configure(visible=True)
    x0,y0,x1,y1=extent
    assert coords and all(x0<=x<=x1 and y0<=y<=y1 for x,y in coords), (name,len(coords))
    return len(coords)


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    p=draw()
    png,src=out/"good-window.png",out/"good-window.gpaint"
    p.export(png)
    p.save(src)
    q=Canvas.load(src)
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        restored=Path(tmp)/"reopened.png"
        q.export(restored)
        assert png.read_bytes()==restored.read_bytes()
    moon=hide_check(q,"Tin moon in the center window",(122,61,202,122))
    fish=hide_check(q,"Tin fish and their wire feet",FISH_EXTENT)
    assert p.render()==q.render()
    q.active=next(i for i,l in enumerate(q.layers) if l["name"]=="Tin moon in the center window")
    q.configure(visible=False)
    q.export(out/"other-window.png")
    print(f"Exact PNG on reopen; {moon} changes confined to the center pane, {fish} to the fish and their feet.")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path)
    build(cli.parse_args().out)
