"""Editable paired GPT Paint plates for A Bell for the Fog."""
from math import cos, sin, tau
from pathlib import Path
import json, random, sys
from studio import Canvas

W,H=360,224
def plate(advance=0):
    c=Canvas(W,H,"#25384a")
    r=c.rectangle
    def l(a,b,ink,w=1): c.stroke([a,b],ink,width=w)
    def p(points,ink): c.polygon(points,ink)
    def oval(x,y,rx,ry,ink):
        p([(round(x+rx*cos(i*tau/60)),round(y+ry*sin(i*tau/60))) for i in range(60)],ink)
    c.add_layer("Slate water and low fog")
    for y in range(120):
        k=y/119
        r((0,y,W,y+1),"#%02x%02x%02x"%(int(48+120*k),int(74+107*k),int(90+101*k)))
    p([(0,81),(31,68),(86,71),(119,85),(163,89),(212,83),(259,72),(307,73),(360,88),(360,115),(0,126)],"#a8babf")
    p([(0,96),(57,90),(96,96),(142,105),(178,106),(207,99),(263,95),(312,103),(360,101),(360,132),(0,132)],"#c3cdca")
    c.add_layer("Wren Pier, rails and wet seams")
    p([(96,105),(253,105),(360,175),(360,224),(0,224),(0,173)],"#465565")
    for j,(y0,y1) in enumerate(zip((106,113,124,139,159,185,209),(113,124,139,159,185,209,224))):
        left=max(0,round(96-1.42*(y0-105)))
        right=min(360,round(253+1.51*(y0-105)))
        yy=y0+2
        l((left,yy),(right,yy),("#6b7880","#738187","#5a6b76")[j%3],2)
        a=min(360,175+5*j)
        l((a,y0+3),(a-10,y1-1),"#374857",1)
        l((left,y1),(right,y1),"#293b49",2)
    for x,y,h in ((36,129,62),(80,113,49),(112,105,36),(270,111,40),(302,131,54),(343,157,72)):
        r((x-4,y-h,x+5,y),"#4b6371");r((x-4,y-h,x-2,y),"#91a0a4")
    l((21,73),(112,77),"#536b77",5);l((270,77),(360,92),"#536b77",5)
    c.add_layer("Mist swallowing the far posts")
    for y in (84,92,98):
        l((109,y),(260,y+2),"#aebcbf",1)
    c.add_layer("Bench and rope")
    p([(0,102),(50,107),(81,126),(35,128),(0,118)],"#866e61")
    p([(0,116),(77,126),(77,133),(0,125)],"#433c44")
    r((20,122,27,160),"#394454")
    l((225,18),(225,123),"#8b735d",2)
    r((209,10,240,15),"#405661")
    p([(217,16),(233,16),(235,27),(240,32),(209,32),(214,27)],"#bc9466")
    l((210,33),(239,33),"#f1c58f",1)
    c.add_layer("Two saucers and the quiet visitor")
    oval(248,149,19,4,"#283d4b");oval(248,147,16,4,"#c7c7b6");oval(248,146,12,2,"#879b9e")
    oval(193,178,33,7,"#2d4352");oval(193,175,31,7,"#d9ddcf");oval(193,174,24,4,"#8fa6a9")
    p([(174,173),(170,169),(172,163),(179,162),(180,155),(188,150),(193,151),(199,155),(204,154),(212,159),(216,168),(212,173),(203,175),(189,176)],"#e8ece0")
    p([(180,170),(182,162),(190,158),(199,162),(209,162),(211,169),(202,172),(189,173)],"#c5d4cb")
    l((170,176),(211,176),"#fff0ca",1)
    c.add_layer("Plank wear and scattered beads")
    rnd=random.Random(731)
    for _ in range(208):
        y=rnd.randrange(112,224);x=rnd.randrange(360)
        if (x<105-1.4*(y-105) or x>253+1.51*(y-105)
            or 159<x<225 and 144<y<185 or 225<x<273 and 142<y<154): continue
        l((x,y),(min(359,x+rnd.randrange(1,6)),y),rnd.choice(("#526775","#657582","#879393")),1)
    c.add_layer("Nina’s boot: "+("half an inch closer" if advance else "waiting"))
    def b(pts,ink):p([(x+advance,y) for x,y in pts],ink)
    b([(45,194),(75,182),(131,176),(149,180),(153,186),(136,196),(84,209),(50,207)],"#32424d")
    b([(47,121),(76,124),(79,161),(90,172),(125,171),(137,175),(140,182),(138,189),(84,196),(46,192)],"#c49556")
    b([(45,185),(83,190),(140,183),(140,190),(84,199),(45,195)],"#354352")
    b([(51,128),(63,131),(65,168),(74,181),(52,181)],"#e3b374")
    b([(93,174),(123,173),(135,177),(132,180),(99,181)],"#f1c891")
    return c

def build(dest):
    dest.mkdir(parents=True,exist_ok=True)
    values=[]
    for name,step in (("saucer",0),("boot",4)):
        c=plate(step)
        png=dest/(name+".png")
        project=dest/(name+".gpaint")
        c.save(project);c.export(png)
        q=Canvas.load(project)
        values.append(q.render())
        assert q.render()==c.render()
        temp=dest/"check.png";q.export(temp)
        assert png.read_bytes()==temp.read_bytes()
        temp.unlink()
    a,b=values
    cells=[(i%W,i//W) for i in range(W*H) if a[4*i:4*i+4]!=b[4*i:4*i+4]]
    assert len(cells)>200 and all(43<=x<=157 and 120<=y<=210 for x,y in cells)
    (dest/"change-mask.json").write_text(json.dumps({"width":W,"height":H,"cells":cells},separators=(",",":"))+"\n")
    print(len(cells),"changed pixels; all within the boot and its shadow.")

if __name__=="__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
