"""Two editable GPT Paint states of Bell Street's ticket window."""
import json
from pathlib import Path
from studio import Canvas

W,H=360,224
MASK=(115,62,245,107)
GLYPHS={
 "N":("10001","11001","10101","10011","10001"),
 "E":("11111","10000","11110","10000","11111"),
 "X":("10001","01010","00100","01010","10001"),
 "T":("11111","00100","00100","00100","00100"),
 "H":("10001","10001","11111","10001","10001"),
 "R":("11110","10001","11110","10100","10010"),
}

def station(word):
    c=Canvas(W,H,"#1d293e")
    r=c.rectangle
    def l(a,b,ink,w=1):
        c.stroke([a,b],ink,width=w)
    c.add_layer("Winter brickwork")
    r((8,8,352,216),"#815e63")
    r((8,156,352,216),"#4c4b60")
    r((8,198,352,216),"#7d7886")
    for j,y in enumerate(range(15,156,13)):
        l((8,y),(352,y),"#6b4f57")
        for x in range(12+17*(j%2),350,34):
            l((x,y),(x,y+13),"#6b4f57")
    for y in (166,180,194,210):
        l((8,y),(352,y),"#393947")
    for x in range(28,350,48):
        l((x+16,156),(x,216),"#393947")
    c.add_layer("Window and brass sill")
    r((92,36,268,166),"#3b2e3d")
    r((97,40,263,160),"#ba9a77")
    r((104,47,256,152),"#2c3b4d")
    r((108,50,252,150),"#49596b")
    r((109,110,251,150),"#a07959")
    for x in (109,178,247):
        r((x,49,x+4,151),"#342d36")
    r((90,152,270,163),"#d1ae72")
    r((90,159,270,166),"#6b4b52")
    l((91,153),(267,153),"#eed29a",2)
    c.add_layer("Kettle and chipped cup")
    c.polygon([(142,130),(147,120),(168,120),(173,132),(168,149),(145,149)],"#244856")
    c.polygon([(171,131),(180,124),(182,126),(173,139)],"#244856")
    l((147,126),(141,119),"#172d40",3)
    l((141,119),(137,123),"#172d40",3)
    r((152,116,165,120),"#c7a37b")
    r((201,133,219,147),"#ead5aa")
    r((218,135,225,143),"#ead5aa")
    r((219,137,223,141),"#795d59")
    r((203,132,206,134),"#a07959")
    r((197,147,223,150),"#bfad9e")
    c.add_layer("Four-letter brass service sign")
    r((110,56,250,111),"#342c39")
    r((113,59,247,108),"#bf8853")
    r(MASK,"#28333c")
    for x in (120,239):
        r((x,64,x+2,66),"#a47f64")
    c.add_layer(f"Replaceable tiles: {word}")
    for i,cx in enumerate((124,153,182,211)):
        r((cx-2,69,cx+23,102),"#38434a")
        for y,row in enumerate(GLYPHS[word[i]]):
            for x,bit in enumerate(row):
                if bit=="1":
                    xx,yy=cx+4*x,75+4*y
                    r((xx,yy,xx+4,yy+4),"#f8dda8")
        l((cx-2,95),(cx+22,95),"#202a33")
    c.add_layer("Bell Street tile and winter dust")
    r((133,17,227,30),"#694953")
    for x in range(137,225,6):
        r((x,21,x+4,25),"#e6c9a9")
    for x,y in ((21,189),(31,193),(47,201),(109,199),(290,189),(302,195),(318,201),(329,202)):
        r((x,y,x+8,y+2),"#c4b9b1")
    return c

def build(where):
    where.mkdir(parents=True,exist_ok=True)
    rendered=[]
    for name in ("NEXT","HERE"):
        base=where/name.lower()
        c=station(name)
        c.save(base.with_suffix(".gpaint"))
        c.export(base.with_suffix(".png"))
        q=Canvas.load(base.with_suffix(".gpaint"))
        raw=q.render()
        assert raw==c.render()
        check=where/"reopen.png"
        q.export(check)
        assert check.read_bytes()==base.with_suffix(".png").read_bytes()
        check.unlink()
        rendered.append(raw)
    before,after=rendered
    changes=[(n%W,n//W) for n in range(W*H) if before[4*n:4*n+4]!=after[4*n:4*n+4]]
    l,t,r,b=MASK
    assert len(changes)>200 and all(l<=x<r and t<=y<b for x,y in changes)
    (where/"change-mask.json").write_text(json.dumps({"width":W,"height":H,"cells":changes},separators=(",",":"))+"\n")
    print(f"{len(changes)} changed pixels; all outside the sign are identical.")

if __name__=="__main__":
    import sys
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
