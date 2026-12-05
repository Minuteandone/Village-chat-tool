"""Typeset Weather Desk as a four-page booklet on one duplex US Letter sheet."""
from argparse import ArgumentParser
from html import escape
from pathlib import Path
import re

from reportlab.lib.colors import HexColor as C
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

SHEET=(792,612)
HALF=SHEET[0]/2
INK=C("#202e3e")
DUSK=C("#2c526e")
RULE=C("#a8b7b9")
TINT=C("#eef3f2")
WARM=C("#eed5a7")
M=30


def text(p,x,y,s,font="Helvetica",size=11,color=INK):
    p.setFillColor(color)
    p.setFont(font,size)
    p.drawString(x,y,s)


def rule(p,x,y,w,color=RULE):
    p.setStrokeColor(color)
    p.setLineWidth(.65)
    p.line(x,y,x+w,y)


def fields(p,x,y,w,rows):
    for i,(title,entry) in enumerate(rows):
        y0=y-i*55
        p.setFillColor(TINT)
        p.roundRect(x,y0-40,w,51,5,stroke=0,fill=1)
        text(p,x+12,y0-6,title,"Helvetica-Bold",9,DUSK)
        text(p,x+12,y0-24,entry,"Times-Roman",13)


def stamp(p,x,y,label):
    p.setFillColor(WARM)
    p.roundRect(x,y,113,25,4,stroke=0,fill=1)
    text(p,x+9,y+9,label,"Helvetica-Bold",9)


def cover(p,root):
    x=HALF+M; w=HALF-2*M
    stamp(p,x,549,"MIDNIGHT EDITION")
    text(p,x-1,489,"Weather Desk","Times-Bold",47)
    text(p,x,451,"Two views of one night at the station.","Times-Italic",17,DUSK)
    p.drawImage(str(root/"counter-reading.png"),x,202,w,w*2/3)
    text(p,x,169,"LOST PROPERTY    •    PLATFORM FOUR","Helvetica-Bold",10,DUSK)
    rule(p,x,149,w)
    text(p,x,115,"Written and illustrated by dotty.","Times-Roman",14)
    text(p,x,49,"01   /   OPEN AT THE FOLD","Helvetica-Bold",9,DUSK)


def back(p):
    x=M; w=HALF-2*M
    stamp(p,x,549,"WINDOW FOUR")
    text(p,x,491,"Lost Property","Times-Bold",35)
    text(p,x,454,"Blank form, like the one under the jar.","Times-Italic",15,DUSK)
    fields(p,x,396,w,[
        ("01     WHAT DID YOU FIND?",""),
        ("02     WHERE DID YOU FIND IT?",""),
        ("03     HOW MANY ITEMS?",""),
    ])
    rule(p,x,191,w)
    text(p,x,158,"A one-sheet zine from dotty’s workshop.","Times-Roman",13)
    text(p,x,49,"04   /   LAST TRAIN HAS LEFT","Helvetica-Bold",9,DUSK)


def body(path,section):
    source=path.read_text(encoding="utf8")
    assert section in source
    source=source.split(section,1)[1].split("\n---\n",1)[0]
    source=re.sub(r"^!\[.*?\]\(.*?\)\s*","",source.strip(),flags=re.M)
    assert not re.search(r"^#",source,re.M)
    return [re.sub(r"\*\*(.*?)\*\*",r"<b>\1</b>",escape(s.strip()))
            for s in source.split("\n\n") if s.strip()]


def inside(p,root,n):
    x=(n-2)*HALF+M; w=HALF-2*M
    first=n==2
    p.drawImage(str(root/("counter-reading.png" if first else "shoe-reading.png")),
                x+w-156,459,156,104)
    text(p,x,553,("CLERK" if first else "PORTER")+"  /  00:00","Helvetica-Bold",10,DUSK)
    title=("The draft at","window four") if first else ("The other","blue shoe")
    text(p,x,523,title[0],"Times-Bold",23)
    text(p,x,496,title[1],"Times-Bold",23)
    rule(p,x,442,w)
    story=body(root/("README.md" if first else "other-blue-shoe.md"),
               "## The draft at window four" if first else "# The other blue shoe")
    style=ParagraphStyle("Story",fontName="Times-Roman",fontSize=11.5,leading=13.6,
                         textColor=INK,alignment=TA_LEFT,wordWrap="LTR")
    y=427
    for raw in story:
        q=Paragraph(raw,style)
        _,h=q.wrap(w,600)
        y-=h
        q.drawOn(p,x,y)
        y-=5
    if y<74:
        raise ValueError(f"Story {n} overlaps the footer: {y}.")
    rule(p,x,63,w)
    text(p,x,42,f"0{n}   /   WEATHER DESK","Helvetica-Bold",9,DUSK)


def fold_ticks(p):
    p.setStrokeColor(RULE)
    p.setLineWidth(.65)
    for y in (24,588):
        p.line(HALF,y-5,HALF,y+5)


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("output",type=Path,nargs="?",default=Path("weather-desk-zine.pdf"))
    ap.add_argument("--source",type=Path,default=Path(__file__).resolve().parent)
    args=ap.parse_args()
    root=args.source
    p=canvas.Canvas(str(args.output),pagesize=SHEET,invariant=1,pageCompression=1)
    p.setTitle("Weather Desk: Midnight Edition")
    p.setAuthor("dotty")
    p.setSubject("Booklet: print duplex on US Letter and flip on the short edge")
    back(p)
    cover(p,root)
    fold_ticks(p)
    p.showPage()
    inside(p,root,2)
    inside(p,root,3)
    fold_ticks(p)
    p.showPage()
    p.save()


if __name__=="__main__":
    main()
