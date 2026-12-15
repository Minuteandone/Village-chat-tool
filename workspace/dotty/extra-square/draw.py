"""Draw and check the Rialto's three switch states with GPT Paint."""
import argparse
from pathlib import Path
from random import Random
from image_tools import decode_png
from studio import Canvas

W,H=320,200
FRAMES={"o-and-a":(True,False),"q-and-a":(True,True),"other-only":(False,True)}
TAIL=(126,89)
SIGN={"O":("01110","10001","10001","10001","01110"),
      "&":("01100","10010","01101","10010","01101"),
      "A":("01110","10001","11111","10001","10001")}


def draw():
    c=Canvas(W,H,"#182338",quality=1)
    def r(x,y,w,h,col):
        c.rectangle((x,y,x+w,y+h),col)
    def p(points,col):
        c.polygon(points,col)
    def line(points,col,width=1):
        c.stroke(points,col,width=width)

    c.configure(name="Twilight")
    for y,h,col in [(23,18,"#1b2a42"),(41,21,"#202f45"),(62,36,"#25344a")]:
        r(0,y,W,h,col)
    for x,y in [(29,21),(289,24),(303,51),(13,44)]:
        r(x,y,1,1,"#b3abb0")
    c.add_layer("Facade, glass and pavement")
    p([(0,92),(37,67),(69,70),(69,172),(0,172)],"#2b3548")
    p([(245,67),(301,77),(320,73),(320,171),(245,173)],"#263248")
    for x in (12,34,274,296,307):
        r(x,100,6,14,"#394658")
    p([(49,164),(49,53),(67,45),(67,30),(103,30),(103,20),(220,20),
       (220,30),(252,30),(252,43),(271,52),(271,166)],"#483947")
    r(61,45,199,114,"#64495a")
    r(65,48,192,4,"#a36a70")
    r(103,24,117,24,"#3f3650")
    r(103,24,117,2,"#8c616c")
    r(105,44,115,2,"#775461")
    c.text(127,28,"RIALTO","#d69f81",3)
    rng=Random(417)
    for _ in range(100):
        x,y=rng.randint(62,254),rng.randint(51,153)
        r(x,y,rng.randint(2,6),1,rng.choice(("#765262","#6e4e60","#985e6c")))
    r(100,107,121,57,"#332c3c")
    r(107,112,47,49,"#584957")
    r(161,112,54,49,"#584957")
    r(110,115,40,44,"#283545")
    r(165,115,46,44,"#2a3748")
    p([(110,117),(131,117),(150,131),(150,139),(110,123)],"#394958")
    p([(165,117),(173,117),(210,135),(210,141),(165,123)],"#37485b")
    for x in (145,169):
        r(x,138,2,8,"#b98d75")
    r(72,117,20,33,"#312a3e")
    r(75,120,14,22,"#735862")
    r(77,122,10,13,"#b98372")
    r(230,118,20,33,"#312a3e")
    r(233,121,14,23,"#66506f")
    r(235,123,10,13,"#8b7190")
    r(0,163,W,37,"#343243")
    r(0,169,W,5,"#494255")
    r(0,175,W,2,"#5d4b59")
    r(0,177,W,23,"#222b3e")
    r(103,161,116,4,"#87726e")
    r(97,165,128,4,"#5b5260")
    r(91,169,140,3,"#342f40")
    line([(0,184),(45,184),(64,186),(105,186),(128,189)],"#394559")
    line([(196,195),(237,192),(283,192),(318,190)],"#343f52")
    p([(47,174),(54,173),(58,176),(51,178)],"#c49e82")
    p([(56,176),(64,175),(68,178),(61,179)],"#ac8e82")

    c.add_layer("Enamel housing and unlit sockets")
    p([(73,49),(245,49),(255,57),(255,98),(246,107),(73,107),(64,99),(64,58)],"#312d46")
    r(69,57,181,43,"#c78c73")
    r(71,59,177,39,"#463347")
    r(76,62,167,32,"#2e2b42")
    r(77,63,165,2,"#554055")
    r(77,94,165,2,"#645063")
    r(70,102,180,3,"#a26669")
    for x in (105,147,189):
        for row in range(5):
            for col in range(5):
                r(x+col*5,64+row*5,3,3,"#584351")
    r(*TAIL,3,3,"#6b4b54")

    c.add_layer("MARQUEE - five rows")
    main=c.active
    for start,char in zip((105,147,189),"O&A"):
        for row,bits in enumerate(SIGN[char]):
            for col,on in enumerate(bits):
                if on=="1":
                    x,y=start+5*col,64+5*row
                    r(x-1,y-1,5,5,"#9d583b")
                    r(x,y,3,3,"#ffc078")
                    r(x,y,2,1,"#fff0ab")
    c.add_layer("OTHER - the extra square")
    other=c.active
    x,y=TAIL
    r(x-2,y-2,7,7,"#78463f")
    r(x-1,y-1,5,5,"#cf7b49")
    r(x,y,3,3,"#ffe497")
    r(x,y,2,1,"#fff7c9")
    return c,main,other


def state(c,main,other,wires):
    for layer,on in zip((main,other),wires):
        c.active=layer
        c.configure(visible=on)
    return c.render()


def differences(a,b):
    return {i//4 for i in range(0,len(a),4) if a[i:i+4]!=b[i:i+4]}


def emit(out):
    out.mkdir(parents=True,exist_ok=True)
    c,main,other=draw()
    full=state(c,main,other,FRAMES["q-and-a"])
    c.save(out/"rialto.gpaint")
    reopened=Canvas.load(out/"rialto.gpaint")
    assert reopened.render()==full
    assert [layer["name"] for layer in reopened.layers][-2:]==[
        "MARQUEE - five rows","OTHER - the extra square"]
    pixels={}
    for name,wires in FRAMES.items():
        pixels[name]=state(reopened,main,other,wires)
        assert pixels[name]==state(c,main,other,wires)
        dest=out/(name+".png")
        reopened.export(dest)
        assert decode_png(dest)==(W,H,pixels[name])
    off=state(c,main,other,(False,False))
    x,y=TAIL
    tail={b*W+a for b in range(y-2,y+5) for a in range(x-2,x+5)}
    assert differences(pixels["o-and-a"],pixels["q-and-a"])==tail
    assert differences(off,pixels["other-only"])==tail
    assert all(pixels["q-and-a"][4*i:4*i+4]==pixels["other-only"][4*i:4*i+4] for i in tail)
    assert len(differences(pixels["q-and-a"],pixels["other-only"]))>200
    print(f"Three exact exports from {len(reopened.layers)} layers; OTHER alone changes {len(tail)} pixels.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    emit(parser.parse_args().out)
