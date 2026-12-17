"""Two editable GPT Paint plates with one fixed golden center color."""
from pathlib import Path
from math import cos,sin,tau
import random,json,sys
from studio import Canvas

WIDTH, HEIGHT = 400, 248
CENTRES = (111, 289)
CENTRE_INK = "#e1ab69"

def plate(equal=False):
    c=Canvas(WIDTH, HEIGHT, "#18242a")
    r=c.rectangle
    p=c.polygon
    def l(a,b,k,width=1):
        c.stroke([a,b],k,width=width)
    def circle(x,y,rad,k):
        p([(round(x+rad*cos(i*tau/32)),round(y+rad*sin(i*tau/32))) for i in range(32)],k)

    c.add_layer("Dusk workspace and workbench")
    for y in range(HEIGHT):
        t=y/(HEIGHT-1)
        r((0,y,WIDTH,y+1),"#%02x%02x%02x"%(int(20+23*t),int(33+26*t),int(39+26*t)))
    for x,y,w,h in ((18,34,15,69),(45,50,22,59),(339,43,21,71),(370,28,11,58)):
        r((x,y,x+w,y+h),"#283b43")
        r((x,y,x+2,y+h),"#425354")
    r((0,191,WIDTH,197),"#8a6f54")
    r((0,197,WIDTH,HEIGHT),"#5b4a3c")
    l((0,212),(400,211),"#745c47",2)
    l((0,232),(400,230),"#372e2b",2)
    rng=random.Random(4505)
    for _ in range(110):
        x,y=rng.randrange(WIDTH),rng.randrange(195,248)
        l((x,y),(min(x+rng.randrange(2,11),399),y),rng.choice(("#66513e","#725b46","#7c634a")))
    c.add_layer("Copper bodies, glass and mounting feet")
    for x in CENTRES:
        p([(x-60,194),(x-39,185),(x+45,184),(x+62,195),(x+43,204),(x-37,204)],"#3b342e")
        l((x-20,42),(x-15,32),"#957350",3);l((x-15,32),(x+14,32),"#b89a6b",3)
        l((x+14,32),(x+21,43),"#866548",3)
        p([(x-52,55),(x-34,43),(x+34,43),(x+52,55),(x+48,182),(x-48,182)],"#452f2e")
        p([(x-52,59),(x-50,179),(x-42,179),(x-42,58)],"#b19468")
        p([(x+52,59),(x+52,180),(x+42,179),(x+42,58)],"#7a5b45")
        l((x-50,59),(x+50,59),"#e1b57e",2)
        r((x-56,178,x+56,189),"#503a36")
        r((x-56,178,x+56,180),"#c39b66")
        for xx in (x-46,x+46):
            for yy in (65,173):
                circle(xx,yy,3,"#372624")
                l((xx-2,yy-1),(xx+1,yy-1),"#e4bb7e")
    c.add_layer("Collar papers — surrounding colors only")
    collars=("#8c7760","#8c7760") if equal else ("#493b35","#efd2a3")
    for x,k in zip(CENTRES,collars):
        r((x-39,70,x+39,168),k)
    c.add_layer("Amber glass — fixed identical pixels")
    for x in CENTRES:
        r((x-17,96,x+17,144),CENTRE_INK)
    c.add_layer("Paper docket and curled removal strip")
    p([(174,220),(219,219),(229,224),(222,239),(171,237)],"#d3b78c")
    for y,w in ((225,18),(229,31),(233,24)):
        l((184,y),(184+w,y),"#826947")
    l((220,221),(227,223),"#efce9a")
    return c

def pixels(image,rect):
    x0,y0,x1,y1=rect
    return b"".join(image[(y*WIDTH+x0)*4:(y*WIDTH+x1)*4] for y in range(y0,y1))

def build(dest):
    dest.mkdir(exist_ok=True,parents=True)
    images=[]
    for label,equal in (("collars",False),("plain",True)):
        c=plate(equal)
        project=dest/(label+".gpaint")
        out=dest/(label+".png")
        c.save(project);c.export(out)
        again=Canvas.load(project)
        raw=again.render()
        assert raw==c.render()
        proof=dest/"check.png";again.export(proof)
        assert proof.read_bytes()==out.read_bytes()
        proof.unlink()
        images.append(raw)
    a,b=images
    rects=[(x-17,96,x+17,144) for x in CENTRES]
    refs=[pixels(img,rect) for img in images for rect in rects]
    assert all(s==bytes.fromhex(CENTRE_INK[1:]+"ff")*(34*48) for s in refs)
    changes=[(i%WIDTH,i//WIDTH) for i in range(WIDTH*HEIGHT) if a[4*i:4*i+4]!=b[4*i:4*i+4]]
    assert changes and all(70<=y<168 and any(xc-39<=x<xc+39 for xc in CENTRES) for x,y in changes)
    record={"width":WIDTH,"height":HEIGHT,"fixed_windows":rects,"fixed_rgba":[225,171,105,255],
            "pixels_per_window":34*48,"changed_pixels":len(changes)}
    (dest/"comparison.json").write_text(json.dumps(record,indent=2)+"\n")
    print(record)

if __name__=="__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
