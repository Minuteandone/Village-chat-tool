"""Rebuild layered GPT Paint plates for Bench Not Included."""
from pathlib import Path
from studio import Canvas

W,H=320,200
GLYPHS=dict(W=("10001","10001","10101","10101","01010"),E=("111","100","110","100","111"),
            T=("111","010","010","010","010"),P=("110","101","110","100","100"),
            A=("010","101","111","101","101"),I=("111","010","010","010","111"),
            N=("1001","1101","1011","1001","1001"))

def stencil():
    x=0
    for c in "WET PAINT":
        if c!=' ':
            for y,row in enumerate(GLYPHS[c]):
                for j,on in enumerate(row):
                    if on=='1':
                        yield (x+j,y)
        x+=3 if c==' ' else len(GLYPHS[c][0])+1

def picture(coat):
    p=Canvas(W,H,'#f0e0b6')
    r=lambda box,c:p.rectangle(box,c)
    def l(points,c,w=1):
        p.stroke(points,c,width=w)
    p.add_layer('Pavement and background')
    r((8,8,312,192),'#aec5b6')
    r((8,114,312,192),'#c5a78b')
    for y in (124,153,176):
        l([(8,y),(312,y)],'#a88a76',1)
    for x in (32,92,231,287):
        l([(x+15,114),(x,192)],'#a88a76',1)
    p.add_layer('Bench')
    for x in (43,255):
        r((x,118,x+11,167),'#47454f')
    for y in (72,89,106,126):
        r((29,y,291,y+13),'#61434a')
        r((29,y,291,y+9),'#a7674d')
        l([(31,y+2),(289,y+2)],'#cd936b',1)
    p.add_layer('Coat' if coat else 'Warning board')
    if coat:
        p.polygon([(121,41),(144,33),(176,33),(199,41),(248,65),(239,139),(212,148),
                   (196,136),(194,163),(126,163),(124,136),(108,148),(81,139),(72,65)],'#395687')
        for a,b in [((121,56),(124,136)),((200,56),(196,136)),((128,156),(192,156))]:
            l([a,b],'#7397a7',1)
        l([(145,35),(160,43),(175,35)],'#253d65',3)
    else:
        r((81,49,239,114),'#6e534d')
        r((78,45,242,109),'#eee0b9')
        l([(83,105),(236,105)],'#be9b73',1)
    p.add_layer('Reversed contact print' if coat else 'Fresh stencil')
    ticks=list(stencil())
    max_x=max(x for x,y in ticks)
    left=(W-4*(max_x+1))//2
    for x,y in ticks:
        if coat:
            x=max_x-x
        xx=left+4*x; yy=68+4*y
        r((xx,yy,xx+4,yy+4),'#b32e35' if not coat else '#ff705e')
    return p

def build():
    coords=set(stencil())
    width=max(x for x,y in coords)+1
    mirrored={(width-1-x,y) for x,y in coords}
    assert coords!=mirrored and coords=={(width-1-x,y) for x,y in mirrored}
    masks=[]
    for stem,coat in [('warning',False),('coat',True)]:
        source,png=Path(stem+'.gpaint'),Path(stem+'.png')
        p=picture(coat)
        p.save(source)
        p.export(png)
        restored=Canvas.load(source)
        rgba=restored.render()
        assert rgba==p.render()
        ink=bytes.fromhex('ff705eff' if coat else 'b32e35ff')
        masks.append({(i%W,i//W) for i in range(W*H) if rgba[4*i:4*i+4]==ink})
        check=Path('.check.png')
        restored.export(check)
        assert check.read_bytes()==png.read_bytes()
        check.unlink()
    assert len(masks[0])==len(coords)*16
    assert masks[1]=={(W-1-x,y) for x,y in masks[0]}
    print(f'Both GPT Paint plates reopened exactly. {len(masks[0])} rendered ink pixels reflected exactly.')

if __name__=='__main__':
    build()
