"""Paint the steel route board and three magnet arrangements in GPT Paint."""
import argparse
from pathlib import Path
from random import Random
from image_tools import decode_png
from studio import Canvas

W, H = 360, 224
STOP = ((66, 139), (232, 103), (299, 151))
FISH = (154, 111)
FINAL = (271, 123)


def paint():
    c = Canvas(W, H, "#23303b", quality=1)
    def r(x,y,w,h,col):
        c.rectangle((x,y,x+w,y+h),col)
    def line(points,col,n=1):
        c.stroke(points,col,width=n)
    def disc(x,y,n,col):
        c.ellipse((x-n,y-n,x+n+1,y+n+1),col)
    def text(x,y,word,col="#263e43",s=1):
        c.text(x,y,word,col,s)

    c.configure(name="Bus counter and rolled steel edge")
    r(0,174,W,50,"#2a333c")
    r(0,209,W,3,"#40464a")
    c.polygon([(20,194),(340,194),(358,221),(5,222)],"#222932")
    r(12,17,337,190,"#151f28")
    r(14,13,331,190,"#537678")
    r(18,16,323,183,"#96b5a9")
    r(20,19,319,176,"#d8dbc0")
    r(21,20,317,2,"#edf0d7")
    r(21,192,317,3,"#bcbea1")
    rng=Random(726)
    for _ in range(150):
        x,y=rng.randint(25,322),rng.randint(26,185)
        r(x,y,rng.randint(1,6),1,rng.choice(("#d4d7bd","#daddc5","#daddc5","#cdcfb5")))
    for x,y in [(27,27),(331,27),(27,186),(331,186)]:
        disc(x,y,4,"#9b9f8b")
        disc(x,y,3,"#c1c7b5")
        line([(x-2,y+1),(x+2,y-1)],"#6a7774")
    c.add_layer("Enamel route, playground and stops")
    text(46,34,"TUESDAY LIBRARY","#29494f",3)
    text(47,57,"ROUTE  06","#59716a",1)
    line([(43,69),(316,69)],"#8f9c85")
    for x,y in [(112,151),(122,156),(139,154),(181,146),(193,143),(207,157),(211,161)]:
        c.polygon([(x-2,y+3),(x,y-3),(x+3,y+3)],"#a4b794")
    r(220,90,34,22,"#c3ccb0")
    for a,b in [((220,90),(253,90)),((253,90),(253,112)),((253,112),(220,112)),((220,112),(220,90))]:
        line([a,b],"#9bad91")
    line([(237,91),(237,111)],"#a5b599")
    route=[(66,139),(100,139),(114,134),(128,120),(140,111),(154,111),
           (171,111),(187,106),(204,103),(232,103),(250,104),(261,112),
           (271,123),(285,138),(299,151)]
    line(route,"#537674",10)
    line(route,"#86a09a",5)
    for x,y in STOP:
        disc(x,y,7,"#4c6a68")
        disc(x,y,4,"#e6dfb2")
    text(41,159,"LAUNDRY",s=1)
    text(213,77,"SCHOOL",s=1)
    text(263,170,"TURNAROUND",s=1)
    c.add_layer("Bench and fixed paper-clip fish")
    fish = c.active
    x,y=FISH
    r(x-12,y-22,25,3,"#8b6d43")
    r(x-10,y-18,21,2,"#96794d")
    r(x-9,y-16,2,4,"#8b6d43")
    r(x+7,y-16,2,4,"#8b6d43")
    clip=[(x-13,y+1),(x-8,y-4),(x-2,y-6),(x+6,y-3),(x+13,y+4),
          (x+12,y-5),(x+5,y+1),(x-4,y+5),(x-10,y+4),(x-13,y+1),
          (x-6,y+1),(x-3,y-2)]
    line([(a+1,b+1) for a,b in clip],"#3d5f5e",3)
    line(clip,"#b6c8c4",2)
    line(clip[:4],"#f5f1d7",1)

    def bus(x,y,name):
        c.add_layer(name)
        l=c.active
        def frame(x,y):
            return [(x-18,y-7),(x-14,y-12),(x+11,y-12),(x+17,y-7),
                    (x+17,y+7),(x-18,y+7)]
        c.polygon(frame(x+2,y+3),"#6b5b52")
        c.polygon(frame(x,y),"#8e3c40")
        c.polygon(frame(x,y-2),"#c75349")
        r(x-12,y-9,19,6,"#ffda99")
        r(x-10,y-8,4,4,"#8f8473")
        r(x-3,y-8,3,4,"#bb8368")
        r(x+10,y-7,4,5,"#e9aa71")
        r(x-15,y,27,3,"#e88f65")
        disc(x-9,y+6,3,"#373840")
        disc(x+10,y+6,3,"#373840")
        return l
    layers=(bus(*STOP[0],"Red library at the laundry"),
            bus(STOP[1][0]+9,STOP[1][1]+4,"Red library beside the playground"),
            bus(*FINAL,"Red library on the way to the turnaround"))
    return c, fish, layers


def frame(c,fish,buses,show,active):
    for layer,on in [(fish,show),*((n,i==active) for i,n in enumerate(buses))]:
        c.active=layer
        c.configure(visible=on)
    return c.render()


def export(out):
    out.mkdir(parents=True,exist_ok=True)
    c,fish,buses=paint()
    saved=frame(c,fish,buses,True,0)
    c.active=buses[0]
    project=out/"route.gpaint"
    c.save(project)
    reopened=Canvas.load(project)
    assert reopened.render()==saved
    plates={}
    for label,show,index in [("laundry",False,0),("school",True,1),("toward-turnaround",True,2)]:
        rgba=frame(reopened,fish,buses,show,index)
        assert rgba==frame(c,fish,buses,show,index)
        dest=out/(label+".png")
        reopened.export(dest)
        assert decode_png(dest)==(W,H,rgba)
        plates[label]=rgba
    # The school and turnaround change only at the two red-library positions.
    a,b=(plates[k] for k in ("school","toward-turnaround"))
    changed=[(i%W,i//W) for i in range(W*H) if a[4*i:4*i+4]!=b[4*i:4*i+4]]
    assert len(changed)>800
    assert all(any(abs(x-h)<=22 and abs(y-v)<=16 for h,v in [(241,107),FINAL])
               for x,y in changed)
    assert all(a[(y*W+FISH[0]-17)*4:(y*W+FISH[0]+18)*4] ==
               b[(y*W+FISH[0]-17)*4:(y*W+FISH[0]+18)*4] for y in range(87,120))
    print(f"Three plates from {len(reopened.layers)} layers; fish and route fixed while {len(changed)} red-library pixels change.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    export(p.parse_args().out)
