"""Three editable GPT Paint plates for The Smallest Stop."""
from pathlib import Path
from tempfile import TemporaryDirectory
from math import hypot
from random import Random
import json
import sys
from studio import Canvas

W,H=420,252
INK='#33363c'
GOLD='#d29a32'
DOT=(306,166,322,182)
OUT=Path(__file__).resolve().parent

def plate(name):
    c=Canvas(W,H,'#333d46')
    def p(pts,col): c.polygon(pts,col,samples=1)
    def r(x0,y0,x1,y1,col): c.rectangle((x0,y0,x1,y1),col,samples=1)
    def e(box,col): c.ellipse(box,col,samples=1)
    def line(pts,width,col):
        for (x,y),(u,v) in zip(pts,pts[1:]):
            n=hypot(v-y,u-x)
            a,b=(y-v)*width/(2*n),(u-x)*width/(2*n)
            p([(x+a,y+b),(u+a,v+b),(u-a,v-b),(x-a,y-b)],col)
            e((u-width/2,v-width/2,u+width/2,v+width/2),col)
    def grain(seed,count,x0,y0,x1,y1,colors):
        rng=Random(seed)
        for _ in range(count):
            x,y=rng.randrange(x0,x1-4),rng.randrange(y0,y1)
            r(x,y,x+rng.randrange(1,5),y+1,rng.choice(colors))
    if name=='van':
        c.add_layer('Van side panel')
        r(0,14,W,19,'#44515b');r(0,224,W,227,'#263139')
        c.add_layer('Route paper and old sticker marks')
        p([(33,26),(366,18),(382,219),(42,228)],'#222e35')
        p([(29,21),(364,14),(377,213),(38,223)],'#eee2bd')
        grain(40,330,43,29,359,210,('#e6d8b1','#f4eacb','#d9cda6'))
        for x,y,n in [(60,47,24),(113,64,28),(168,36,24),(215,78,27),(250,111,22),(75,130,21),(169,174,25)]:
            r(x,y,x+n,y+12,'#faf0d4');r(x+1,y+12,x+n,y+13,'#cebea1')
        c.add_layer('Route and unmarked side roads')
        line([(45,175),(107,111),(158,115),(207,145),(284,97),(363,69)],6,'#8f9b8f')
        line([(68,68),(107,111),(125,173),(155,210)],2,'#b3a98c')
        line([(231,26),(257,84),(284,97),(327,124),(349,203)],2,'#b3a98c')
        line([(207,145),(236,183),(287,177)],2,'#a59980')
        for x,y in [(107,111),(158,115),(207,145),(284,97)]:
            e((x-3,y-3,x+3,y+3),'#eee2bd')
        c.add_layer('Mustard stop sticker');e(DOT,GOLD)
        c.add_layer('Hand stops short')
        p([(420,232),(384,213),(366,193),(352,185),(339,168),(331,165),(328,169),
           (345,197),(344,212),(366,240),(398,252),(420,252)],'#a86659')
        p([(420,230),(387,206),(369,191),(357,182),(342,165),(333,162),(329,166),
           (348,192),(355,212),(377,235),(406,248),(420,246)],'#cb8c74')
        line([(338,167),(344,172),(347,177)],2,'#e5af90')
    elif name=='court':
        c.add_layer('Candle Court pavement')
        r(0,0,W,83,'#53676a');r(0,83,W,H,'#8d8882')
        p([(0,138),(420,61),(420,89),(0,177)],'#aaa69a')
        p([(0,177),(420,89),(420,99),(0,190)],'#676e6e')
        for x in range(0,420,38):
            line([(x,2),(x,83)],2,'#475a5d')
        grain(91,330,0,93,W,H,('#858079','#98948b','#a19b91'))
        c.add_layer('Drain and chair')
        p([(286,184),(337,170),(369,180),(319,195)],'#485154')
        for x in range(293,331,8): line([(x,183-(x-293)*.27),(x+25,190-(x-293)*.27)],2,'#777e78')
        line([(258,143),(228,191)],5,'#344049');line([(304,146),(320,175)],5,'#344049')
        line([(238,92),(270,174)],5,'#2f3e45');line([(291,82),(311,157)],5,'#2f3e45')
        p([(230,73),(286,63),(298,102),(242,115)],'#d0ae71')
        p([(246,126),(298,115),(316,136),(260,151)],'#e0bd7a')
        line([(260,151),(316,136)],4,'#ad8e56')
        c.add_layer('Returns crate with brass bell')
        p([(36,129),(140,103),(219,127),(110,157)],'#38444b')
        p([(36,129),(110,157),(110,229),(39,203)],'#355962')
        p([(110,157),(219,127),(213,202),(110,229)],'#45727a')
        p([(47,130),(141,110),(203,128),(111,151)],'#24363b')
        for i in range(4):
            line([(122,172+i*12),(202,150+i*12)],3,'#31565d')
        p([(71,130),(145,114),(182,129),(107,147)],'#dbcfaa')
        p([(86,124),(117,116),(148,127),(117,136)],'#618590')
        e((123,119,159,136),'#936026');e((123,113,159,132),'#d29a32')
        e((128,114,154,126),'#ebbe5f');r(146,112,151,118,'#f1d896')
        line([(150,128),(165,129)],3,'#664727')
    else:
        c.add_layer('Lobby shelf')
        r(0,0,W,H,'#596660')
        for y in range(7,H,33): r(0,y,W,y+2,'#4d5a55')
        c.add_layer('Cereal cardboard')
        p([(26,26),(384,15),(391,215),(49,235)],'#3b4742')
        p([(21,19),(379,11),(387,207),(44,229)],'#c8a879')
        grain(95,430,44,24,376,202,('#bda070','#d2b385','#c19b66'))
        p([(24,20),(112,18),(105,27),(27,30)],'#debc89')
        c.add_layer('Crayon path and three landmarks')
        line([(66,130),(98,131),(107,153),(130,164),(181,157),(208,131),
              (235,136),(257,155),(283,151),(314,174)],5,'#55716f')
        p([(51,117),(54,79),(91,85),(88,117)],'#72554c')
        p([(47,85),(69,65),(96,87)],'#904f49');r(64,92,77,116,'#ad8260')
        line([(127,104),(139,130),(126,143)],3,INK);line([(148,103),(159,128),(153,142)],3,INK)
        p([(123,98),(149,96),(152,112),(126,115)],'#8b5948')
        p([(133,124),(155,119),(161,129),(139,136)],'#a16a51')
        r(181,176,221,195,'#70615a')
        for x in range(186,220,6):r(x,180,x+2,193,'#a48d75')
        line([(295,155),(294,109),(340,99),(343,158)],4,'#8f5552')
        for x,y,xx in [(305,119,333),(306,131,335),(307,143,336)]:
            line([(x,y),(xx,y-4)],3,'#85504a')
        c.add_layer('Mustard stop sticker');e(DOT,GOLD)
    return c

def build(root):
    root.mkdir(parents=True,exist_ok=True)
    pictures={}
    with TemporaryDirectory() as tmp:
        for name in ('van','court','card'):
            c=plate(name); raw=c.render()
            f=root/(name+'.gpaint'); png=root/(name+'.png')
            c.save(f);c.export(png)
            q=Canvas.load(f); assert raw==q.render()
            other=Path(tmp)/'again.png';q.export(other)
            assert other.read_bytes()==png.read_bytes()
            pictures[name]=raw
    coords=lambda raw,col:{(i//4%W,i//4//W) for i in range(0,len(raw),4) if raw[i:i+4]==bytes.fromhex(col[1:]+'ff')}
    a=coords(pictures['van'],GOLD);b=coords(pictures['card'],GOLD)
    assert a==b and len(a)>150
    data={'width':W,'height':H,'editable_plates':3,'identical_dot_pixels':len(a),
          'dot_bounds':[min(x for x,y in a),min(y for x,y in a),max(x for x,y in a),max(y for x,y in a)],
          'reopened_pngs_byte_identical':True}
    (root/'proof.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)

if __name__=='__main__': build(Path(sys.argv[1]) if len(sys.argv)>1 else OUT)
