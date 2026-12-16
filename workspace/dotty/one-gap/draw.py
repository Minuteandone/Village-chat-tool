"""Draw seven reusable courier poses for One Gap, Two Takes in GPT Paint."""
import argparse
from pathlib import Path
from random import Random
from image_tools import decode_png
from studio import Canvas

W,H=320,192
FLOOR=155
SOLE="#392b36"
# name, hip, cap center, rear foot and lead foot.
POSES=[
 ("ready",(97,134),(99,113),(88,155),(108,155)),
 ("gather",(99,140),(107,121),(88,155),(108,155)),
 ("push",(110,126),(123,112),(93,155),(117,143)),
 ("apex",(166,94),(179,76),(155,114),(186,106)),
 ("reach",(222,114),(229,96),(208,129),(242,143)),
 ("land",(250,137),(257,120),(236,151),(260,155)),
 ("settle",(250,134),(254,113),(249,155),(260,155)),
]


def draw():
    c=Canvas(W,H,"#202438",quality=1)
    def r(x,y,w,h,color):
        c.rectangle((x,y,x+w,y+h),color)
    def poly(pts,col):
        c.polygon(pts,col)
    def line(pts,col,w=1):
        c.stroke(pts,col,width=w)
    def el(x,y,a,b,col):
        c.ellipse((x-a,y-b,x+a+1,y+b+1),col)

    c.configure(name="Painted dusk")
    r(0,0,W,50,"#272b43")
    r(0,50,W,47,"#33394e")
    r(0,97,W,58,"#414753")
    el(215,47,18,18,"#d1c3a0")
    el(223,41,15,15,"#292d43")
    for x,y in [(44,58),(76,24),(111,51),(130,29),(161,55),(238,31),(282,49),(303,24)]:
        r(x,y,2,1,"#a89281")
    c.add_layer("Fixed stage, rails and parcel stop")
    poly([(0,129),(36,103),(57,110),(89,95),(118,119),(155,108),
          (192,131),(217,114),(239,103),(277,109),(320,89),(320,158),(0,158)],"#38394a")
    poly([(0,142),(35,128),(77,132),(94,125),(114,142),(164,129),
          (190,143),(214,137),(237,123),(262,128),(281,117),(320,132),(320,157),(0,157)],"#484654")
    r(0,155,W,37,"#252a38")
    for x,w in [(0,116),(244,76)]:
        poly([(x,155),(x+w,155),(x+w-7 if x==0 else x+w,169),
              (x+w-9 if x==0 else x+w,192),(x,192)],"#686066")
        r(x,155,w,3,"#e2c59a")
        r(x,159,w,2,"#a98674")
        for k in range(x+4,x+w-4,11):
            r(k,172+(k%3)*3,6,1,"#827271")
    rng=Random(729)
    for y in (164,171,179,188):
        for x in range(131+rng.randrange(6),238,11):
            r(x,y,rng.randrange(2,7),1,"#38394a")
    # A small empty parcel stand, outside the landing footprint.
    r(291,137,19,18,"#514252")
    r(294,135,14,16,"#a87566")
    r(295,137,12,3,"#cf9b78")
    r(297,142,7,2,"#6e5361")
    r(300,140,2,6,"#6e5361")

    ids=[]
    for name,hip,cap,rear,lead in POSES:
        c.add_layer("Courier · "+name)
        ids.append(c.active)
        x,y=hip
        cx,cy=cap
        bx,by=rear
        fx,fy=lead
        # Rear knee, forward knee, and one flat contact per shoe.
        line([(x-3,y),(round((x+bx)/2)-3,by-8),(bx,by-5)],"#856976",6)
        line([(x+4,y-1),(round((x+fx)/2)+3,fy-9),(fx,fy-5)],"#cab28d",7)
        r(bx-5,by-3,10,3,SOLE);r(fx-3,fy-3,10,3,SOLE)
        r(bx-5,by-4,9,1,"#af795f");r(fx-3,fy-4,10,1,"#e0a273")
        el(x-11,y-6,8,8,"#334f54")
        r(x-17,y-9,6,6,"#548080")
        poly([(x-6,y+1),(x-8,y-11),(cx-7,cy+4),(cx+9,cy+3),
              (x+10,y-8),(x+9,y+2)],"#e2c59a")
        line([(x-5,y-2),(x+6,y-13)],"#4c6d70",3)
        # The cap has the same arrangement of bright spots in every pose.
        poly([(cx-16,cy+2),(cx-13,cy-8),(cx-5,cy-14),(cx+6,cy-14),
              (cx+14,cy-10),(cx+18,cy-3),(cx+18,cy+3),(cx+9,cy+6),(cx-10,cy+6)],"#9d4c4e")
        poly([(cx-13,cy-2),(cx-11,cy-9),(cx-4,cy-13),(cx+5,cy-13),
              (cx+14,cy-8),(cx+16,cy-3),(cx+9,cy),(cx-10,cy+1)],"#cd725a")
        el(cx-5,cy-7,3,2,"#f3c595")
        el(cx+7,cy-9,2,1,"#f3c595")
        r(cx+12,cy-5,3,2,"#e9ab7b")
        r(cx+5,cy+8,3,3,"#3a3038")
        r(cx+6,cy+8,1,1,"#fff1ce")
        # The hand keeps hold of the envelope even at the apex.
        hx,hy=x+16,y-10
        line([(x+5,y-8),(x+10,y-5),(hx,hy)],"#d2a780",4)
        poly([(hx-2,hy-6),(hx+9,hy-8),(hx+11,hy),(hx,hy+2)],"#f0d9a5")
        line([(hx,hy-5),(hx+4,hy-2),(hx+8,hy-6)],"#bd926c")
        r(hx+5,hy-2,2,2,"#ba6857")
    return c,ids


def state(c,ids,selected):
    for i,n in enumerate(ids):
        c.active=n
        c.configure(visible=i==selected)
    return c.render()


def export(out):
    out.mkdir(parents=True,exist_ok=True)
    c,ids=draw()
    base=state(c,ids,-1)
    first=state(c,ids,0)
    c.active=ids[0]
    proj=out/"courier.gpaint"
    c.save(proj)
    again=Canvas.load(proj)
    assert again.render()==first
    for i,(name,hip,cap,*feet) in enumerate(POSES):
        pixels=state(again,ids,i)
        assert pixels==state(c,ids,i)
        file=out/(name+".png")
        again.export(file)
        assert decode_png(file)==(W,H,pixels)
        changed=[(j%W,j//W) for j in range(W*H) if pixels[4*j:4*j+4]!=base[4*j:4*j+4]]
        assert len(changed)>700
        assert max(y for x,y in changed)==max(y for x,y in feet)-1
        # Each fixed ground contact has actual shoe pixels just above its platform.
        for x,y in feet:
            if y==FLOOR:
                assert x<116 or x>=244
                k=((y-1)*W+x)*4
                assert pixels[k:k+4]==bytes((57,43,54,255))
    assert POSES[0][3:]==POSES[1][3:] and POSES[5][4]==POSES[6][4]
    print("Seven exact pose exports from nine layers; no shoe pixels below the ledges and fixed contact points verified.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    export(p.parse_args().out)
