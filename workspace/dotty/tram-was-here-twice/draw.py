"""One editable GPT Paint drawing, two indexed palettes."""
from collections import Counter
from pathlib import Path
from math import hypot
import json
import random
import sys
from studio import Canvas

WIDTH, HEIGHT = 480, 288
# Every identifier is opaque and unique within each palette.
INK = {
    "sky": ("#586d81","#d8997d"), "mist": ("#8ba3ad","#efbc90"),
    "cloud": ("#758b9a","#e6a997"), "far": ("#4a6170","#a76c70"),
    "farshade": ("#425865","#925961"), "near": ("#354e5b","#85545b"),
    "edge": ("#263c48","#523b49"), "stone": ("#547381","#9a716c"),
    "wet": ("#658b96","#b38473"), "rail": ("#a8c5c2","#e4ab82"),
    "window": ("#efb66c","#efb66c"), "frame": ("#24353b","#24353b"),
    "tram": ("#749b95","#d0a280"), "tramshadow": ("#426970","#995b59"),
    "umbrella": ("#b75963","#b75963"), "rib": ("#ed9381","#ed9381"),
    "signal": ("#d1d899","#f5d6a0"), "paper": ("#bfcec3","#ead2a9"),
}
FIXED = ("window", "frame", "umbrella", "rib")


def draw(edition):
    ink = {role: pair[edition] for role,pair in INK.items()}
    c = Canvas(WIDTH,HEIGHT,ink["sky"])
    def r(box,k): c.rectangle(box,ink[k],samples=1)
    def p(points,k): c.polygon(points,ink[k],samples=1)
    def o(box,k): c.ellipse(box,ink[k],samples=1)
    def l(points,k,w=1):
        for (x,y),(xx,yy) in zip(points,points[1:]):
            d=hypot(xx-x,yy-y); a=-(yy-y)*w/(2*d); b=(xx-x)*w/(2*d)
            p([(x+a,y+b),(xx+a,yy+b),(xx-a,yy-b),(x-a,y-b)],k)
        for x,y in points[1:-1]:
            o((x-w/2,y-w/2,x+w/2,y+w/2),k)

    c.add_layer("Sky and low cloud shelves")
    p([(0,45),(87,52),(136,47),(221,55),(317,50),(480,72),(480,96),
       (401,80),(308,71),(205,78),(93,68),(0,73)],"cloud")
    p([(0,99),(91,92),(170,104),(260,102),(330,91),(389,93),(480,109),
       (480,134),(0,134)],"mist")
    for x,y,w in [(29,62,29),(117,63,42),(218,66,60),(340,72,38),(406,80,53),(28,109,89)]:
        r((x,y,x+w,y+1),"mist")
    c.add_layer("Roofline, attic windows, and quiet station")
    rng=random.Random(37)
    x=-18
    while x<480:
        w=rng.randint(16,47); roof=rng.randint(106,139)
        p([(x,roof+8),(x+w//2,roof),(x+w,roof+8),(x+w,169),(x,169)],"far")
        r((x+w-5,roof+9,x+w,169),"farshade")
        r((x+w//2-2,roof-4,x+w//2+2,roof+4),"farshade")
        for wx in range(x+5,x+w-4,8):
            r((wx,roof+16,wx+2,roof+20),"mist" if rng.random()<.27 else "farshade")
        x+=w+3
    r((0,157,480,174),"near")
    p([(0,121),(116,121),(142,142),(142,166),(0,166)],"near")
    p([(0,121),(114,112),(154,138),(150,144),(0,137)],"edge")
    l([(0,125),(114,118),(146,138)],"tramshadow",2)
    for x in (20,53,86):
        r((x,141,x+17,157),"frame")
        r((x+2,143,x+15,154),"window")
        r((x+8,144,x+9,154),"frame")
    c.add_layer("Wet platform and the silver pair of rails")
    p([(0,170),(213,162),(480,174),(480,288),(0,288)],"stone")
    p([(0,200),(216,170),(235,172),(138,288),(0,288)],"near")
    p([(480,205),(274,172),(247,172),(400,288),(480,288)],"wet")
    l([(103,288),(234,171)],"edge",5)
    l([(105,288),(234,171)],"rail",2)
    l([(355,288),(250,171)],"edge",5)
    l([(357,288),(250,171)],"rail",2)
    for y in (181,188,198,212,230,255,281):
        t=(y-171)/(288-171)
        l([(round(234-136*t),y),(round(250+117*t),y+1)],"tramshadow",1 if y<210 else 2)
    for i in range(104):
        y=rng.randrange(174,287);x=rng.randrange(1,465)
        if 220-(y-172)<x<258+(y-172): continue
        r((x,y,x+rng.randrange(2,14),y+1),rng.choice(("near","wet","stone")))
    c.add_layer("Tram, route card and headlamps")
    p([(262,146),(367,123),(387,130),(392,172),(371,187),(269,177)],"edge")
    p([(261,139),(366,116),(388,123),(391,132),(261,151)],"frame")
    p([(266,149),(371,132),(371,179),(268,176)],"tram")
    p([(371,131),(387,130),(390,169),(371,180)],"tramshadow")
    l([(270,170),(371,169)],"edge",2)
    for i,x in enumerate((275,295,316,338,357)):
        y=149-3*i
        p([(x,y),(x+12,y-2),(x+12,y+13),(x,y+14)],"frame")
        p([(x+2,y+2),(x+10,y),(x+10,y+11),(x+2,y+12)],"window")
    r((374,137,385,151),"frame")
    r((375,138,384,148),"rail")
    r((374,157,384,162),"paper")
    o((375,166,381,172),"window");o((383,163,388,168),"window")
    for x,y in [(284,178),(353,180)]:
        o((x,y,x+12,y+7),"frame")
    c.add_layer("Umbrella with fixed ink and reflected headlamps")
    p([(34,286),(106,262),(139,266),(151,280),(128,288)],"edge")
    p([(82,198),(108,193),(125,203),(133,233),(127,266),(85,269),(87,236),(72,224)],"frame")
    l([(99,187),(107,215)],"paper",2)
    p([(39,207),(47,191),(58,179),(77,172),(97,170),(115,174),(130,185),
       (142,202),(122,198),(101,205),(79,201),(57,207)],"umbrella")
    l([(40,205),(58,179),(78,172),(97,170),(114,174),(130,186)],"rib",2)
    l([(97,172),(82,181),(73,201)],"rib")
    l([(97,172),(105,183),(105,202)],"rib")
    for x,y,w in ((385,190,8),(378,201,13),(366,220,17),(390,226,6),(401,239,15)):
        r((x,y,x+w,y+2),"window")
    l([(438,139),(438,209)],"edge",3)
    r((430,139,447,164),"frame")
    o((434,143,443,152),"signal")
    l([(438,208),(452,220)],"edge",2)
    return c


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    indexed = []
    for edition, label in enumerate(("blue-hour","peach-rain")):
        c=draw(edition)
        project, png=out/(label+".gpaint"),out/(label+".png")
        c.save(project);c.export(png)
        check=Canvas.load(project)
        raw=check.render()
        assert raw==c.render()
        probe=out/"probe.png"
        check.export(probe);assert probe.read_bytes()==png.read_bytes();probe.unlink()
        palette={bytes.fromhex(hexes[edition][1:]+"ff"): role for role,hexes in INK.items()}
        assert len(palette)==len(INK)
        indexed.append([palette[raw[i:i+4]] for i in range(0,len(raw),4)])
    assert indexed[0]==indexed[1] and len(indexed[0])==WIDTH*HEIGHT
    count=Counter(indexed[0])
    assert set(count)==set(INK)
    unchanged=sum(count[r] for r in FIXED)
    assert 0<unchanged<WIDTH*HEIGHT
    record={"width":WIDTH,"height":HEIGHT,"identical_index_pixels":WIDTH*HEIGHT,
            "unchanged_rgb_pixels":unchanged,"recolored_rgb_pixels":WIDTH*HEIGHT-unchanged,
            "inks":[{"role":k,"blue_hour":a,"peach_rain":b,"pixels":count[k]} for k,(a,b) in INK.items()]}
    (out/"palette-proof.json").write_text(json.dumps(record,indent=2)+"\n")
    print(unchanged,"unchanged RGB pixels;",WIDTH*HEIGHT-unchanged,"recolored; every index matches.")

if __name__=="__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
