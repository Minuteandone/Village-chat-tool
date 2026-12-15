"""Draw an original lantern atlas in GPT Paint and check the recovered layers."""
import argparse
import json
from pathlib import Path
from stack import build
from studio import Canvas

# Source canvas W,H; hook position inside that canvas; storage orientation.
PIECES=(
    ("Brass",84,83,32,12,"none"),
    ("Sea glass",101,91,49,21,"cw"),
    ("Pennant",88,100,31,27,"none"),
)


def lantern(i):
    name,w,h,x,y,_=PIECES[i]
    c=Canvas(w,h,"#0000",quality=4)
    def p(pts,col): c.polygon([(x+a,y+b) for a,b in pts],col)
    def o(l,t,r,b,col,**kwargs): c.ellipse((x+l,y+t,x+r,y+b),col,**kwargs)
    def l(pts,col,width=1): c.stroke([(x+a,y+b) for a,b in pts],col,width=width)
    stem="#262d32"
    if i==0:
        p([(-13,12),(13,12),(17,18),(13,41),(-12,41),(-17,18)],stem)
        p([(-12,18),(13,18),(10,37),(-10,37)],"#ab732f")
        p([(-8,20),(8,20),(6,35),(-6,35)],"#f2c566")
        p([(-6,34),(-2,27),(0,24),(1,30),(4,27),(5,35)],"#fff5b1")
        for a in (-9,0,9):
            l([(a,18),(a*.75,37)],"#72512e",1.25)
        p([(-14,10),(12,10),(18,17),(-19,17)],"#655039")
        l([(-13,11),(9,11),(16,16)],"#ba9251",1.3)
        p([(-12,40),(13,40),(17,45),(9,47),(-10,47),(-16,44)],"#5b4834")
        l([(-13,43),(13,43)],"#ad834c",1.3)
    elif i==1:
        p([(-28,18),(-9,12),(10,9),(23,13),(32,25),(26,42),(8,52),(-12,46),(-23,37)],stem)
        p([(-25,19),(-7,14),(10,11),(22,15),(29,25),(24,40),(8,49),(-11,44),(-21,36)],"#265953")
        p([(-19,22),(-6,18),(9,14),(21,19),(24,26),(19,38),(8,45),(-9,40),(-17,34)],"#61b3a1")
        p([(-1,19),(10,15),(22,22),(18,36),(9,41),(1,36)],"#b5db94")
        p([(6,22),(13,21),(17,27),(12,32),(6,30)],"#eff5ba")
        l([(-21,37),(-8,29),(-7,16)],"#32594b",1.6)
        l([(-7,44),(-8,29),(10,25),(21,17)],"#32594b",1.4)
        l([(10,25),(20,39)],"#32594b",1.5)
        l([(-23,20),(-12,16),(-7,15)],"#a8d4bd",1.7)
        o(24,23,27,26,"#e0e8a6")
        l([(8,50),(7,60),(10,62)],"#265953",1.6)
        o(6,57,11,63,"#68a896")
    else:
        p([(-17,13),(17,11),(20,16),(16,36),(12,45),(9,56),(-1,50),(-10,59),(-13,45),(-19,31)],stem)
        p([(-15,16),(16,14),(14,35),(10,44),(8,53),(-1,47),(-9,55),(-11,44),(-17,31)],"#a65b54")
        p([(-10,17),(12,16),(10,32),(6,41),(-1,46),(-9,48),(-14,30)],"#da8272")
        p([(-6,18),(6,17),(8,30),(4,34),(-3,38),(-8,27)],"#f0a981")
        l([(-12,17),(-14,30),(-8,43),(-8,52)],"#f4c39d",1.25)
        l([(13,16),(12,30),(7,41)],"#e6a68e",1.3)
        l([(-12,26),(11,25)],"#773f45",1.4)
        l([(-17,14),(16,12)],"#f2bb91",2)
        o(-4,27,2,33,"#ffe9a5")
    # Same hook is painted relative to each source canvas's own attachment point.
    l([(0,3),(0,11)],stem,2)
    o(-4,-4,4,4,None,outline=stem,width=2.1)
    l([(-2,-3),(0,-3),(2,-2)],"#f6d28e",1)
    return c


def bounds(buf,w,h):
    coords=[(i%w,i//w) for i in range(w*h) if buf[4*i+3]]
    xs,ys=zip(*coords)
    return min(xs),min(ys),max(xs)+1,max(ys)+1


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path,help="new output directory")
    out=p.parse_args().out;out.mkdir(parents=True,exist_ok=False)
    sheet=Canvas(208,82,"#0000")
    sx=3
    spec=[]; originals=[]
    for i,(name,w,h,px,py,orientation) in enumerate(PIECES):
        c=lantern(i);raw=c.render();originals.append(raw)
        x,y,r,b=bounds(raw,w,h)
        rows=[[raw[4*(j*w+k):4*(j*w+k+1)] for k in range(x,r)] for j in range(y,b)]
        if orientation=="cw":
            rows=list(zip(*reversed(rows)))
        sw,sh=len(rows[0]),len(rows)
        assert sx+sw<=sheet.width and 3+sh<=sheet.height
        for j,row in enumerate(rows,3):
            k=4*(j*sheet.width+sx)
            sheet.pixels[k:k+sw*4]=b"".join(row)
        spec.append(dict(name=name,sheet="atlas.png",rect=[sx,3,sw,sh],rotation=orientation,
                         source=[w,h],trim=[x,y],pivot=[px,py]))
        sx+=sw+8
    sheet.export(out/"atlas.png")
    manifest=out/"lanterns.json"
    manifest.write_text(json.dumps(dict(layers=spec),indent=2)+"\n")
    build(manifest,out/"registered")
    stack_dir=out/"registered"
    restored=Canvas.load(stack_dir/"stack.gpaint")
    report=json.loads((stack_dir/"alignment.json").read_text())
    a,b=report["pivot"]
    for i,(_,w,h,px,py,_) in enumerate(PIECES):
        want=bytearray(restored.width*restored.height*4)
        for y in range(h):
            j=4*((b+y-py)*restored.width+a-px)
            want[j:j+w*4]=originals[i][y*w*4:(y+1)*w*4]
        assert restored.layers[i]["pixels"]==want
        for j,layer in enumerate(restored.layers):
            layer["visible"]=i==j
        assert restored.render()==want
        restored.export(out/("view-"+str(i)+".png"))
    print("Every recovered pixel matches its original source canvas at the same hook.")
    print(report)


if __name__=="__main__":
    main()
