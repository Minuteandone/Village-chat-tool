"""Four-fold symmetry makes two different turns photograph the same."""
import hashlib
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageSequence
from studio import Canvas

W, H, MID, RADIUS = 112, 112, 56, 34
TICKS = 16
STEPS = (3, -1)


def plate():
    c=Canvas(W,H,'#10262c',quality=1)
    c.configure(name='Blue enamel backing')
    c.rectangle((3,3,108,108),'#142f35',outline='#577b75',width=1)
    c.rectangle((6,6,105,105),None,outline='#253f42',width=1)
    c.add_layer('Brass race and hub')
    c.ellipse((8,8,103,103),'#1a3539',outline='#ba9461',width=2)
    c.ellipse((16,16,95,95),'#15292e',outline='#785b3c',width=2)
    c.ellipse((24,24,87,87),'#1a3438',outline='#3d5a54',width=1)
    c.ellipse((44,44,67,67),'#355653',outline='#be9a69',width=2)
    c.ellipse((50,50,61,61),'#192d30',outline='#72938b',width=1)
    c.polygon([(56,52),(59,56),(56,59),(52,56)],'#debc7c')
    c.add_layer('Fixed exposure ticks')
    for k in range(TICKS):
        angle=k*math.tau/TICKS
        inside=42 if k%4==0 else 44
        pts=[(MID+round(i*math.sin(angle)),MID-round(i*math.cos(angle))) for i in (inside,45)]
        c.stroke(pts,'#f4c783' if k%4==0 else '#7b775c',width=1)
    for x,y in ((10,10),(101,10),(10,101),(101,101)):
        c.ellipse((x-2,y-2,x+2,y+2),'#71928a')
    return c


def lamp():
    c=Canvas(22,22,(0,0,0,0),quality=1)
    c.configure(name='Bezel')
    c.ellipse((0,0,21,21),'#283c37')
    c.ellipse((2,2,19,19),'#b57b40')
    c.ellipse((3,3,18,18),'#7c492d')
    c.add_layer('Amber glass')
    c.ellipse((5,5,16,16),'#e6934a')
    c.ellipse((6,6,15,15),'#f5bd65')
    c.ellipse((8,8,13,13),'#ffe4a1')
    c.stroke([(6,7),(7,6),(9,5)],'#ffe8b2',width=1)
    return c


def mark():
    c=Canvas(8,8,(0,0,0,0),quality=1)
    c.configure(name='Turquoise chalk dot')
    c.polygon([(3,0),(7,3),(4,7),(0,4)],'#214a48')
    c.polygon([(3,1),(6,3),(4,6),(1,4)],'#a8f7cf')
    c.rectangle((3,2,4,3),'#e9ffe4')
    return c


def source(root,name,canvas):
    project=root/(name+'.gpaint')
    canvas.save(project)
    loaded=Canvas.load(project)
    assert canvas.render()==loaded.render()
    with TemporaryDirectory() as temp:
        png=Path(temp)/(name+'.png')
        loaded.export(png)
        image=Image.open(png).convert('RGBA')
    assert image.tobytes()==canvas.render()
    return image


def centers():
    return [(MID+round(RADIUS*math.sin(i*math.tau/TICKS)),
             MID-round(RADIUS*math.cos(i*math.tau/TICKS))) for i in range(TICKS)]


def frame(base,chip,dot,xy,phase,tag):
    image=base.copy()
    # Paint lamps in screen order: their identities don't affect paint order.
    for k in sorted((phase+i*4)%TICKS for i in range(4)):
        x,y=xy[k]
        image.alpha_composite(chip,(x-11,y-11))
    if tag:
        x,y=xy[phase%TICKS]
        image.alpha_composite(dot,(x-4,y-4))
    return image.convert('RGB')


def pair(a,b):
    image=Image.new('RGB',(2*W+8,H),'#10262c')
    image.paste(a,(0,0))
    image.paste(b,(W+8,0))
    return image


def gif(path,images):
    colors=sorted({rgb for im in images for rgb in zip(*(iter(im.tobytes()),)*3)})
    assert len(colors)<=256
    codes={rgb:i for i,rgb in enumerate(colors)}
    palette=bytes(v for rgb in colors for v in rgb)+bytes((256-len(colors))*3)
    indexed=[]
    for im in images:
        raw=bytes(codes[rgb] for rgb in zip(*(iter(im.tobytes()),)*3))
        entry=Image.frombytes('P',im.size,raw)
        entry.putpalette(palette)
        indexed.append(entry)
    indexed[0].save(path,save_all=True,append_images=indexed[1:],duration=200,loop=0,optimize=False)
    with Image.open(path) as g:
        decoded=[im.convert('RGB').tobytes() for im in ImageSequence.Iterator(g)]
        assert decoded==[im.tobytes() for im in images]


def build(root):
    root.mkdir(exist_ok=True,parents=True)
    base,chip,dot=(source(root,n,f()) for n,f in (('race',plate),('lamp',lamp),('chalk',mark)))
    xy=centers()
    assert len(set(xy))==TICKS
    marked=[frame(base,chip,dot,xy,k,True) for k in range(TICKS)]
    unmarked=[frame(base,chip,dot,xy,k,False) for k in range(4)]
    atlas=Image.new('RGB',(5*W,4*H))
    for i,im in enumerate(unmarked+marked):
        atlas.paste(im,(i%5*W,i//5*H))
    atlas.save(root/'exposures.png')
    plain=[]; tagged=[]; diff=[]
    for n in range(TICKS):
        a,b=((s*n)%TICKS for s in STEPS)
        left=frame(base,chip,dot,xy,a,False)
        right=frame(base,chip,dot,xy,b,False)
        assert left.tobytes()==right.tobytes()==unmarked[a%4].tobytes()
        lm,rm=marked[a],marked[b]
        difference=sum(x!=y for x,y in zip(zip(*(iter(lm.tobytes()),)*3),zip(*(iter(rm.tobytes()),)*3)))
        assert (difference==0)==(n%4==0)
        diff.append(difference)
        plain.append(pair(left,right))
        tagged.append(pair(lm,rm))
    gif(root/'unmarked.gif',plain[:4])
    gif(root/'marked.gif',tagged)
    result={'size':[W,H],'atlas_columns':5,'unmarked_frames':4,
            'ticks_per_turn':TICKS,'steps_per_exposure':STEPS,'exposure_ms':200,
            'centers':xy,'different_pixels_with_chalk':diff,
            'atlas_sha256':hashlib.sha256((root/'exposures.png').read_bytes()).hexdigest()}
    (root/'measurement.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
