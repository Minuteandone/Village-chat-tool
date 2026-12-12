"""Draw two vending-machine receipts using editable GPT Paint layers."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from studio import Canvas

W, H = 352, 224
GLYPHS = {
  "A": "2557555", "B": "6556556", "C": "3444443", "D": "6555556",
  "E": "7446447", "F": "7446444", "G": "3447553", "H": "5557555",
  "I": "7222227", "L": "4444447", "N": "5777755", "O": "2555552",
  "P": "6556444", "R": "6556555", "S": "3442116", "T": "7222222",
  "U": "5555557", "W": "5555775", "X": "5552555",
  "0": "7555557", "1": "2622227", "2": "6112447", "7": "7112222",
  "8": "7557557", ":": "0020200", " ": "0000000",
}


def draw(shoe):
    p = Canvas(W,H,"#19332f")
    p.set_quality(2)

    def box(x0,y0,x1,y1,fill):
        p.rectangle((x0,y0,x1,y1),fill)

    def line(x0,y0,x1,y1,fill,width=1):
        p.stroke([(x0,y0),(x1,y1)],fill,width=width)

    def text(cx,y,s,label,fill):
        x = cx - (len(label)*4-1)*s//2
        for j,char in enumerate(label):
            for k,row in enumerate(GLYPHS[char]):
                for i in range(3):
                    if int(row) & (4>>i):
                        xx, yy = x+(4*j+i)*s, y+k*s
                        box(xx,yy,xx+s,yy+s,fill)

    p.add_layer("Platform tiles and enamel cabinet")
    box(0,0,W,179,"#788474")
    for i in range(6):
        for j in range(8):
            x,y=j*48-(i%2)*24,i*34
            box(x+1,y+1,x+47,y+33,["#a8ad92","#9da98e","#a1a789"][(i*3+j*7+i*j)%3])
            line(x+3,y+3,x+45,y+3,"#d3d0ab57")
    box(0,174,W,224,"#443e3a")
    box(0,175,W,179,"#d0ba8c")
    p.polygon([(39,202),(276,171),(338,188),(327,224),(38,224)],"#2e2d2d")
    p.polygon([(49,19),(69,11),(287,11),(315,26),(315,199),(291,217),(49,217)],"#172e2a")
    p.polygon([(289,14),(313,27),(313,194),(289,211)],"#19483f")
    p.polygon([(51,21),(70,14),(284,14),(295,24),(68,29)],"#8eb296")
    p.polygon([(53,23),(285,21),(290,31),(290,208),(282,214),(54,214)],"#376f5d")
    box(56,30,59,209,"#85aca0")
    box(288,36,291,207,"#bbbe9472")
    box(65,33,278,203,"#266254")
    box(70,37,274,198,"#43836c")
    p.polygon([(70,38),(132,38),(89,197),(70,197)],"#9db59135")
    for x,y in ((64,30),(281,30),(64,202),(281,202)):
        p.ellipse((x-2,y-2,x+2,y+2),"#183e37")
        line(x-1,y,x+1,y,"#afbb91")
    # The metal bezel and empty lower cup recess.
    box(77,51,269,78,"#18372f")
    box(81,53,265,75,"#142d2c")
    text(173,57,2,"EXACT CHANGE","#bed489")
    box(80,88,220,110,"#183b34")
    box(83,90,217,108,"#b0be91")
    box(87,93,213,105,"#132f2c")
    line(89,105,212,105,"#e2ca8e",1)
    box(222,87,267,188,"#235448")
    box(224,89,265,185,"#3a715c")
    for y,label,fill in ((95,"TEA","#eed191"),(123,"SOUP","#ebbb83"),(151,"RECEIPT","#ddb888")):
        box(227,y+2,262,y+24,"#173c33")
        box(226,y,261,y+21,fill)
        line(228,y+2,259,y+2,"#fff2c5")
        text(244,y+7,1,label,"#2f3831")
    box(82,186,219,199,"#214b40")
    box(94,190,208,196,"#14332d")
    p.polygon([(0,48),(30,45),(31,78),(0,82)],"#332f2f")
    p.polygon([(0,50),(27,48),(29,75),(0,78)],"#543a32")
    text(13,55,2,"P2","#f1cf92")

    p.add_layer("Receipt paper and torn edge")
    p.polygon([(89,103),(213,103),(216,176),(211,177),(207,181),(202,178),
               (197,181),(192,178),(187,180),(182,178),(177,181),(172,178),
               (167,181),(162,178),(157,180),(152,177),(147,180),(142,177),
               (137,180),(132,177),(127,180),(122,177),(117,178),(112,176),
               (107,179),(102,176),(97,179),(92,176)],"#1c4135")
    p.polygon([(89,103),(211,103),(212,174),(207,172),(203,176),(198,173),
               (193,176),(188,173),(183,176),(178,172),(173,176),(168,173),
               (163,176),(158,173),(153,176),(148,173),(143,176),(138,173),
               (133,176),(128,173),(123,176),(118,173),(113,176),(108,173),
               (103,175),(98,173),(93,175),(89,172)],"#f6deb0")
    box(90,103,210,107,"#bda277")
    box(93,108,209,110,"#ebcc99")
    line(98,142,203,142,"#bba77d",1)
    box(98,159,202,172,"#edcc9a")

    p.add_layer("Printed forecast")
    text(152,112,2,"08:17 TEA","#383d32")
    text(151,131,1,"WEST END OF BENCH","#414237")
    text(151,156,2,shoe+" SHOE","#583e32")
    return p


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    pngs=[]
    for variant,shoe in (("one-shoe","ONE"),("no-shoe","NO")):
        p=draw(shoe)
        png,project=out/(variant+".png"),out/(variant+".gpaint")
        p.export(png)
        p.save(project)
        q=Canvas.load(project)
        with TemporaryDirectory() as tmp:
            check=Path(tmp)/"reopened.png"
            q.export(check)
            assert check.read_bytes()==png.read_bytes()
        pngs.append(q.render())
    one,no=pngs
    different=[(i%W,i//W) for i in range(W*H) if one[i*4:i*4+4]!=no[i*4:i*4+4]]
    assert different and all(116<=x<=186 and 155<=y<=170 for x,y in different)
    print(f"Exact PNG after reopening both projects. Only {len(different)} pixels in the verdict line differ.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    build(parser.parse_args().out)
