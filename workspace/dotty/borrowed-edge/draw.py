"""Draw one layered GPT Paint plate, and export three exact crops."""
from argparse import ArgumentParser
from pathlib import Path
from random import Random
from image_tools import decode_png
from studio import Canvas

W,H=396,222
CROPS={"brass":188,"oak":107,"ruler":34}


def draw():
    c=Canvas(W,H,"#f7edda",quality=2)
    p=c.polygon
    def o(x,y,w,h,col): c.ellipse((x,y,x+w,y+h),col)
    def l(pts,col,w=1): c.stroke(pts,col,width=w)
    rng=Random(335)
    c.add_layer("Cream sketch paper")
    for _ in range(345):
        x,y=rng.randrange(W),rng.randrange(H)
        l([(x,y),(x+rng.choice((1,2,4,5)),y+rng.choice((0,.5,1)))],
          rng.choice(("#9c7e5830","#e1be9035","#fffafa90")),.64)
    c.add_layer("Half-erased table line")
    for x in range(43,111,5):
        dy=(x-43)*.28
        l([(x,143+dy),(x+5,144+dy)],rng.choice(("#8aa1ae72","#7c9aab50","#547a9045")),1.1)
    l([(49,148),(77,155),(104,161)],"#9fadb143",.8)
    p([(67,153),(94,160),(68,176)],"#d0c4b18c")
    p([(67,155),(90,160),(68,172)],"#ebdfc7")
    l([(67,154),(69,174),(94,160)],"#9386786f",.8)
    l([(69,168),(79,162)],"#b776645e",.9)
    l([(70,171),(82,164)],"#b776645e",.9)
    c.add_layer("Pajama cuff and three fingers")
    p([(107,162),(119,155),(137,141),(145,142),(156,157),(151,169),(128,188),(116,187)],"#aaa4a3")
    l([(109,163),(116,164),(136,149)],"#71758a",1.5)
    for x,y in [(116,170),(125,166),(129,171),(122,178),(132,162),(136,166),(139,153),(144,164)]:
        o(x,y,3,2,"#76667a7f")
    p([(138,145),(149,134),(163,129),(177,128),(185,131),(188,137),(181,143),
       (169,147),(184,147),(187,151),(184,156),(174,158),(185,158),(187,162),
       (184,166),(170,168),(165,175),(153,176)],"#c58c76")
    l([(140,146),(151,138),(164,132),(177,131),(183,134)],"#885b53",1.45)
    l([(145,147),(160,136),(178,134)],"#e5bc9a",1.8)
    l([(163,148),(174,146),(182,148),(185,151),(182,154),(170,156)],"#8f655b",1.2)
    l([(168,161),(183,159),(185,162),(181,166),(174,167),(165,174)],"#906858",1.1)
    o(176,132,6,4,"#f1c7ab")
    c.add_layer("Blue ceramic")
    o(215,167,112,13,"#a3937d34")
    p([(188,114),(367,109),(365,130),(357,148),(343,161),(323,172),(295,176),
       (265,177),(238,173),(219,165),(204,153),(191,141),(188,134),(188,126)],"#36628b")
    p([(192,119),(352,121),(345,141),(332,155),(310,168),(283,172),
       (248,169),(227,162),(209,148)],"#4d81ab")
    p([(198,123),(270,129),(268,143),(245,154),(219,153),(205,141)],"#72a8c7")
    l([(231,165),(257,174),(293,175),(327,169),(344,159)],"#2c527a",2)
    for _ in range(76):
        x,y=rng.randint(215,337),rng.randint(130,155)
        l([(x,y),(x+rng.randint(1,7),y+1)],rng.choice(("#173c6333","#a2cfe533","#bad7e646")),.78)
    o(188,88,179,49,"#315a83")
    o(190,90,174,44,"#8bb5cb")
    o(197,94,163,36,"#537fa1")
    o(208,97,142,29,"#2d5880")
    o(217,109,117,15,"#416f94")
    l([(195,110),(206,102),(223,97),(243,94),(267,92),(292,92),(315,95),(330,98)],"#c6d9db",1.65)
    l([(203,122),(222,128),(241,132),(256,133),(273,134)],"#c0d9de",1.4)
    l([(277,134),(300,133),(319,130),(339,126),(353,121)],"#bfd9db",1.4)
    l([(270,134),(274,134)],"#f7edda",1.05)
    return c


def emit(out):
    out.mkdir(parents=True,exist_ok=True)
    c=draw()
    c.save(out/"bowl.gpaint")
    c.export(out/"bowl.png")
    master=c.render()
    assert Canvas.load(out/"bowl.gpaint").render()==master
    assert decode_png(out/"bowl.png")== (W,H,master)
    for name,left in CROPS.items():
        reopened=Canvas.load(out/"bowl.gpaint")
        reopened.crop((left,0,W,H))
        dst=out/(name+".png")
        reopened.export(dst)
        expect=b"".join(master[4*(y*W+left):4*((y+1)*W)] for y in range(H))
        assert decode_png(dst)==(W-left,H,expect)
        print(f"{name}: every pixel matches the source plate at x={left}")
    print(f"Reopened all {len(c.layers)} layers with identical composite pixels.")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    emit(parser.parse_args().out)
