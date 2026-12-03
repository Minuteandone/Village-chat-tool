#!/usr/bin/env python3
"""Render a small portrait-oriented Tick and Puffling comic."""
from html import escape
from pathlib import Path
import sys
from foundry_portraits import DESIGNS

W,H = 476,923
INK="#24182d"
CREAM="#fff1cb"
MAUVE="#503351"
BRASS="#f3bb73"
TICK="#ea876e"
PUFF="#a7dcbc"


def shape(tag, **attrs):
    return '<'+tag+" "+" ".join(f'{k.replace("_","-")}="{escape(str(v), quote=True)}"'
                                 for k,v in attrs.items())+'/>'

def box(x,y,w,h,c,r=0,**kw):
    return shape("rect",x=x,y=y,width=w,height=h,fill=c,rx=r,**kw)

def stroke(points,c,width=2,**kw):
    return shape("path",d=points,stroke=c,stroke_width=width,fill="none",**kw)

def txt(x,y,words,size=17,c=CREAM,bold=600,center=False):
    return (f'<text x="{x}" y="{y}" font-family="system-ui,sans-serif" font-size="{size}" '
            f'font-weight="{bold}" fill="{c}" text-anchor="{"middle" if center else "start"}">'
            f'{escape(words)}</text>')

def sprite(n,x,y,s=5,angle=0,blink=False):
    rows = DESIGNS[n]
    fill = {"#":INK,"o":INK,"@":TICK if n=="Tick" else PUFF,"+":CREAM}
    out=[f'<g transform="translate({x} {y}) rotate({angle} {7*s} {4*s})" shape-rendering="crispEdges">']
    paths = {}
    for r,row in enumerate(rows):
        for c,ch in enumerate(row):
            if ch in fill:
                ypix = r*s+(s//2 if blink and ch=="o" else 0)
                hpix = 2 if blink and ch=="o" else s
                paths.setdefault(fill[ch],[]).append(f"M{c*s} {ypix}h{s}v{hpix}h{-s}z")
    out.extend(shape("path",d="".join(pieces),fill=color) for color,pieces in paths.items())
    return "".join(out)+"</g>"

def bubble(x,y,w,lines,tail=None):
    h = 18+20*len(lines)
    out=[]
    if tail:
        sx=max(x+w*.20,min(tail[0],x+w*.80))
        out.append(shape("path",d=f"M{sx-8} {y+h-4} L{tail[0]} {tail[1]} L{sx+7} {y+h-4}Z",
                         fill=CREAM))
    out.append(box(x,y,w,h,CREAM,7))
    for i,v in enumerate(lines):
        out.append(txt(x+12,y+24+20*i,v,16,INK))
    return "".join(out)

def shadow(x,y,w=30):
    return shape("ellipse",cx=x,cy=y,rx=w,ry=4,fill="#8d5b55")

def sign(x,y,angle=0,words="ON AIR"):
    return (f'<g transform="translate({x} {y}) rotate({angle} 31 12)">' +
            box(0,0,62,24,"#a94958",2,stroke=BRASS,stroke_width=1.5)+
            txt(31,16,words,10,CREAM,800,True)+"</g>")

def scene(i):
    out = [box(0,0,424,183,MAUVE,9),
           shape("ellipse",cx=222,cy=91,rx=157,ry=75,fill="#65415c"),
           box(0,148,424,35,"#bd8170"),
           stroke("M0 148H424",BRASS,2)]
    for x in range(-5,423,40):
        out.append(stroke(f"M{x} 149l-15 34","#a06761",1))
    out.extend([shape("path",d="M0 0H35L27 34 22 108 31 145H0Z",fill="#a84959"),
                shape("path",d="M424 0H389L397 34 402 108 393 145H424Z",fill="#a84959"),
                stroke("M0 87H25M399 87H424",BRASS,3),
                txt(399,171,f"{i:02}",11,INK,800,True)])
    return "".join(out)

def render():
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
         '<title id="title">Room Tone, a Pocket Stage comic</title>',
         '<desc id="desc">Puffling asks for quiet. Tick promises to keep time, then jumps into the rafters when it rings. Puffling suggests recording room tone from up there.</desc>',
         box(0,0,W,H,"#2b1c33"),txt(26,31,"LITTLE GUY FOUNDRY  /  POCKET STAGE COMICS",12,BRASS,800),
         txt(26,71,"Room Tone",40,CREAM,760)]
    panels = [
        lambda: (stroke("M324 0V14",BRASS,2)+sign(293,14)+shadow(100,162)+shadow(289,162)+
                 sprite("Tick",65,105)+sprite("Puff",254,115)+
                 bubble(53,27,230,["Hold still. We’re", "recording room tone."],(280,119))),
        lambda: (stroke("M324 0V14",BRASS,2)+sign(293,14)+shadow(139,162)+shadow(303,162)+
                 sprite("Tick",104,105,blink=True)+sprite("Puff",268,115)+
                 bubble(68,30,205,["I’ll just keep time."],(137,109))+
                 txt(181,144,"tick   tick",12,BRASS,700)),
        lambda: (stroke("M324 0L311 38",BRASS,2)+sign(282,37,-26)+shadow(231,161,20)+shadow(325,159)+
                 stroke("M220 143q-49-36-4-77M245 137q-19-24-13-60",BRASS,2,stroke_dasharray="6 5")+
                 sprite("Tick",215,17,6,-27)+sprite("Puff",291,110,5,6)+
                 txt(53,90,"DING!",43,BRASS,900)+
                 stroke("M212 28l-10-8M225 17l-2-10M303 25l11-6",BRASS,3)),
        lambda: (stroke("M303 0V31",BRASS,2)+sign(272,31,-12,"ON AIR")+
                 sprite("Tick",299,-3,4,25,True)+shadow(310,160,24)+sprite("Puff",275,114)+
                 bubble(63,58,207,["Take two. This time,", "from the ceiling."],(299,122))+
                 txt(55,166,"♪",21,BRASS,800))
    ]
    for i,f in enumerate(panels,1):
        y=89+(i-1)*197
        out.extend([f'<defs><clipPath id="panel{i}">{box(0,0,424,183,"white",9)}</clipPath></defs>',
                    f'<g transform="translate(26 {y})" clip-path="url(#panel{i})">',
                    scene(i),f(),"</g>"])
    out.extend([stroke("M26 880H450","#704763",1),
                txt(26,903,"Tick is now a ceiling instrument.",12,"#e6c8d4",500),
                txt(450,903,"01",12,BRASS,750,False).replace('text-anchor="start"','text-anchor="end"'),"</svg>"])
    return "\n".join(out)+"\n"

if __name__=="__main__":
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path("room-tone.svg")
    out.write_text(render(),encoding="utf-8")
