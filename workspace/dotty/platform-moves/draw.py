"""Draw two editable plates and compare two camera setups at every integer step."""
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
from studio import Canvas

ROOT=Path(__file__).resolve().parent
W,H=192,92
CX,CY,CW,CH=42,16,116,66
TRAIN_X,TRAIN_Y=48,41
TRAVEL=40

def station():
    c=Canvas(240,H,'#182332')
    c.add_layer('Night tiles and canopy')
    r=lambda box,col:c.rectangle(box,col,samples=1)
    r((0,7,240,14),'#805756')
    r((0,14,240,19),'#ebb079')
    r((0,19,240,27),'#3d4550')
    r((0,27,240,62),'#383e51')
    for y in (35,45,55):
        r((0,y,240,y+1),'#2e3447')
        for x in range(y%9,240,13):
            r((x,y-8,x+1,y),'#30374a')
    for x in range(11,240,33):
        r((x,19,x+4,63),'#202a37')
        r((x+1,20,x+2,61),'#94a0a2')
        r((x+3,18,x+8,21),'#596671')
    c.add_layer('Sign and lamps')
    r((76,29,115,41),'#172532')
    r((77,30,114,39),'#d4bb81')
    # Three little route marks on the station sign.
    for box in ((81,33,91,35),(93,33,99,35),(102,33,111,35)):
        r(box,'#414557')
    for x in (34,68,118,165,204):
        r((x,23,x+7,25),'#f8cf83')
        r((x+1,25,x+6,27),'#a87855')
    c.add_layer('Platform edge and ties')
    r((0,62,240,69),'#a89880')
    r((0,68,240,71),'#fed384')
    r((0,72,240,76),'#121b26')
    r((0,76,240,79),'#6c7f8c')
    for x in range(2,240,12):
        r((x,79,x+5,86),'#54464a')
    r((0,86,240,87),'#344958')
    return c

def train():
    c=Canvas(64,34)
    r=lambda box,col:c.rectangle(box,col,samples=1)
    p=lambda shape,col:c.polygon(shape,col,samples=1)
    c.add_layer('Wheels and railcar body')
    for x in (8,45):
        c.ellipse((x,25,x+10,33),'#25303a',samples=1)
        c.ellipse((x+3,28,x+7,32),'#879b9d',samples=1)
    p([(1,9),(7,4),(53,4),(62,11),(62,26),(1,26)],'#7d3b41')
    r((6,5,53,8),'#f2bb80')
    r((1,19,62,22),'#e2a676')
    r((0,23,63,27),'#422d35')
    c.add_layer('Warm windows and cab')
    for x in (8,20,34,50):
        r((x,10,x+8,17),'#293a44')
        r((x+1,11,x+7,16),'#ffdd91')
        r((x+3,13,x+6,16),'#c79062')
    r((31,9,32,24),'#593134')
    r((60,18,63,21),'#fff4bf')
    return c

def plate(name,paint,out):
    project=out/(name+'.gpaint')
    png=out/(name+'.png')
    paint.save(project)
    paint.export(png)
    reopened=Canvas.load(project)
    assert reopened.render()==paint.render()
    temp=out/'reopened.png'
    reopened.export(temp)
    assert temp.read_bytes()==png.read_bytes()
    temp.unlink()
    return Image.open(png).convert('RGBA')

def stage(bg,car,d,moving_train):
    camera=CX if moving_train else CX-d
    base=bg.crop((0 if moving_train else d,0,W+(0 if moving_train else d),H))
    base.alpha_composite(car,(TRAIN_X+(d if moving_train else 0),TRAIN_Y))
    crop=base.crop((camera,CY,camera+CW,CY+CH))
    return base,crop,camera

def overview(base,camera):
    base=base.copy()
    a=ImageDraw.Draw(base)
    a.line((23,0,23,8),fill='#e47062',width=2)
    a.polygon([(20,8),(27,8),(23,13)],fill='#e47062')
    a.rectangle((camera-1,CY-1,camera+CW,CY+CH),outline='#f8d379')
    return base

def build(out):
    out.mkdir(exist_ok=True,parents=True)
    bg,car=plate('platform',station(),out),plate('railcar',train(),out)
    counts=[]
    board=Image.new('RGB',(408,328),'#101b24')
    labels=ImageDraw.Draw(board)
    labels.text((9,5),'A  Train moves / platform holds',fill='#ffdb96')
    labels.text((207,5),'B  Train holds / platform moves',fill='#ffdb96')
    for d in range(TRAVEL+1):
        a,ca,xa=stage(bg,car,d,True)
        b,cb,xb=stage(bg,car,d,False)
        assert ca.tobytes()==cb.tobytes()
        box=ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
        pixels=box.get_flattened_data() if hasattr(box,'get_flattened_data') else box.getdata()
        counts.append(sum(p!=(0,0,0) for p in pixels))
        assert (counts[-1]==0)==(d==0)
        if d in (0,20,40):
            y=20+(d//20)*102
            board.paste(overview(a,xa).convert('RGB'),(6,y))
            board.paste(overview(b,xb).convert('RGB'),(204,y))
            labels.text((9,y+91),'Offset '+str(d)+' px',fill='#e0daca')
        if d==TRAVEL:
            ca.save(out/'shared-frame.png')
    board.save(out/'wide-views.png')
    proof={'displacements_checked':list(range(TRAVEL+1)),'world_size':[W,H],
           'camera':[CX,CY,CW,CH],'train_origin':[TRAIN_X,TRAIN_Y],
           'camera_rgb_mismatches':[0]*(TRAVEL+1),'wide_view_rgb_mismatches':counts}
    (out/'proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    print('Matched',len(counts)*CW*CH,'camera pixels in',len(counts),'pairs; final wide views differ at',counts[-1],'pixels.')

if __name__=='__main__':
    build(ROOT)
