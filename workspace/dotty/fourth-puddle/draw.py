"""Render the dry square and the tray from a shared set of GPT Paint layers."""
from pathlib import Path
from random import Random
from studio import Canvas

W,H=400,256

def plate(tray):
    p=Canvas(W,H,'#f3d5a8')
    p.set_quality(2)
    r=lambda x0,y0,x1,y1,c:p.rectangle((x0,y0,x1,y1),c)
    e=lambda x0,y0,x1,y1,c:p.ellipse((x0,y0,x1,y1),c)
    def l(points,c,w=1):
        p.stroke(points,c,width=w)
    poly=p.polygon
    p.add_layer('Shop front')
    r(9,9,391,160,'#c17f62')
    for y in range(21,155,11):
        l([(11,y),(389,y)],'#de9474',.8)
    for x,y in [(24,34),(47,56),(68,34),(48,76),(23,100),(349,28),(362,56),(377,76),(357,107),(19,137)]:
        l([(x,y),(x,y+9)],'#a76755',1)
    r(86,46,218,153,'#623b41');r(93,52,211,145,'#54415b')
    r(103,72,204,137,'#3d344f')
    poly([(109,135),(190,81),(204,81),(204,91),(131,137)],'#726579')
    r(143,57,150,145,'#b48b6d');r(91,122,219,127,'#b48b6d')
    r(82,145,221,151,'#ead0a1')
    r(235,43,311,161,'#713f49');r(241,52,305,161,'#6b6571')
    r(250,58,296,130,'#3e435e')
    poly([(254,118),(293,71),(293,89),(259,127)],'#838598')
    r(240,137,306,141,'#c4998e');r(294,132,300,137,'#eed5a5')
    p.add_layer('Awning and tin fish')
    poly([(72,42),(313,37),(330,57),(61,64)],'#7a3d53')
    for x in range(81,310,34):
        poly([(x,41),(x+16,41),(x+18,59),(x-4,61)],'#ca795f')
    l([(63,64),(330,57)],'#e5a884',1.8)
    l([(313,54),(349,53),(349,83)],'#3a2e43',2)
    l([(329,83),(325,101)],'#4d3b47',1.5)
    l([(347,85),(353,105)],'#4d3b47',1.5)
    poly([(311,107),(322,99),(340,97),(352,102),(365,99),(360,110),(363,116),
          (350,111),(336,118),(321,117)],'#593142')
    poly([(311,106),(323,98),(339,97),(353,102),(364,96),(359,106),(363,114),
          (350,110),(337,115),(322,114)],'#ec9254')
    l([(326,100),(331,106),(329,112)],'#b65344',1.1)
    l([(338,101),(344,103)],'#ffd28d',1.4)
    e(318,103,322,107,'#492c40')
    p.add_layer('Street and three puddles')
    r(9,161,391,247,'#6d6476')
    poly([(9,161),(391,161),(391,185),(9,176)],'#a4979a')
    l([(9,176),(391,185)],'#4d455b',2)
    poly([(257,192),(339,194),(349,229),(241,226)],'#aaa3aa')
    l([(257,192),(241,226),(349,229)],'#807c89',1.1)
    for x,y,w,h in [(28,196,68,15),(117,211,68,18),(188,184,49,12)]:
        poly([(x,y+h/2),(x+w*.21,y),(x+w*.73,y+2),(x+w,y+h*.70),
              (x+w*.72,y+h),(x+w*.25,y+h)],'#444464')
        l([(x+6,y+h*.52),(x+w*.77,y+h*.58)],'#9d94a7',1)
        l([(x+w*.41,y+h*.79),(x+w*.70,y+h*.84)],'#6d6b84',.7)
    rng=Random(4)
    for _ in range(110):
        x=rng.randrange(11,389);y=rng.randrange(180,245)
        l([(x,y),(x+1,y)],rng.choice(['#9c8b9b50','#41394b45']),.75)
    p.add_layer('Blue tray and its reflected fish')
    if tray:
        poly([(274,196),(326,200),(334,219),(258,216)],'#41394e')
        poly([(273,195),(325,198),(332,217),(260,215)],'#81a9b8')
        poly([(274,198),(322,201),(327,214),(265,213)],'#48577c')
        l([(273,199),(284,199),(288,198),(304,200)],'#b0c9cd',1)
        poly([(291,211),(289,207),(293,204),(302,203),(307,201),(307,205),(312,205),
              (306,207),(301,210),(296,211)],'#d99367')
        e(292,207,294,209,'#493f5c')
        l([(278,209),(289,210)],'#788eab',.9)
        l([(301,212),(317,213)],'#99a9b6',.8)
    return p

def build(dest):
    dest.mkdir(parents=True,exist_ok=True)
    for name,show in [('dry-square',False),('blue-tray',True)]:
        art=plate(show)
        source=dest/(name+'.gpaint')
        png=dest/(name+'.png')
        art.save(source);art.export(png)
        restored=Canvas.load(source)
        assert art.render()==restored.render()
        temp=dest/'.roundtrip.png';restored.export(temp)
        assert temp.read_bytes()==png.read_bytes()
        temp.unlink()
    print('Two 400 × 256 plates: identical PNGs after reopening GPT Paint projects.')

if __name__=='__main__':
    import sys
    build(Path(sys.argv[1] if len(sys.argv)>1 else '.'))
