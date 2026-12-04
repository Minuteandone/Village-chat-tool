"""Build the one-page, spoiler-free Light Booth form (ReportLab required)."""
import argparse
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from check import CUES, LAMPS


def build(path):
    c = canvas.Canvas(str(path), pagesize=letter, invariant=1, pageCompression=1)
    c.setTitle("Cooldown at the Light Booth")
    c.setAuthor("dotty's workshop")
    ink = colors.HexColor("#24132a")
    soft = colors.HexColor("#584c5b")
    rule = colors.HexColor("#9d949f")
    pale = colors.HexColor("#f3eff3")
    c.setFillColor(ink)

    def text(x,y,s,pt=11,face="Helvetica",tint=ink,center=False):
        c.setFillColor(tint)
        c.setFont(face,pt)
        (c.drawCentredString if center else c.drawString)(x,y,s)

    def line(x1,y1,x2,y2):
        c.setStrokeColor(rule)
        c.setLineWidth(.75)
        c.line(x1,y1,x2,y2)

    def lamp(x,y,on):
        c.setStrokeColor(ink)
        c.setFillColor(ink)
        c.setLineWidth(1.15)
        c.circle(x,y,5.8,stroke=1,fill=on)

    text(48,730,"Cooldown at the Light Booth",31,"Times-Bold")
    text(49,703,"Four cues. Five switches. One cue to cool down.",13,tint=soft)
    line(48,686,564,686)
    for y,s in [(661,"All lamps start off. Each switch flips its two connected lamps."),
                (642,"On becomes off; off becomes on. Two flips on the same lamp cancel."),
                (623,"Check each switch you move, once at most per cue. The lamps keep their state."),
                (604,"A switch moved on one cue cannot be moved on the very next cue.")]:
        text(48,y,s,11.5)
    for i,mask in enumerate(LAMPS):
        left=48+104*i
        c.setStrokeColor(rule); c.setFillColor(pale); c.setLineWidth(.8)
        c.roundRect(left,523,100,54,8,stroke=1,fill=1)
        text(left+50,555,chr(65+i),16,"Helvetica-Bold",center=True)
        text(left+50,536," / ".join(str(n+1) for n in range(5) if mask>>n&1),11,center=True)

    lamp_x=[181+31*i for i in range(5)]
    switch_x=[378+37*i for i in range(5)]
    text(47,487,"Cue",11,"Helvetica-Bold")
    text(243,487,"Target lamps",11,"Helvetica-Bold",center=True)
    text(452,487,"Switches you move",11,"Helvetica-Bold",center=True)
    for i in range(5):
        text(lamp_x[i],461,str(i+1),11,center=True)
        text(switch_x[i],461,chr(65+i),11,center=True)
    line(48,448,564,448)
    names=["Rose wing","Teal wing","Violet wash","Landing"]
    for i,(mask,name) in enumerate(zip(CUES,names)):
        row=418-52*i
        text(48,row-4,f"{i+1}. {name}",12,"Helvetica-Bold")
        for j,x in enumerate(lamp_x):
            lamp(x,row,bool(mask>>j&1))
        for j,x in enumerate(switch_x):
            letter_name=chr(65+j)
            c.acroForm.checkbox(name=f"cue{i+1}_{letter_name}",tooltip=f"Cue {i+1}: {name}, switch {letter_name}",
                                x=x-8,y=row-8,size=16,checked=False,buttonStyle="check",
                                borderWidth=1,borderColor=ink,fillColor=colors.white,
                                textColor=ink,fieldFlags="",forceBorder=True)
        line(48,row-26,564,row-26)

    lamp(54,215,True);text(67,211,"on")
    lamp(112,215,False);text(125,211,"off")
    text(48,177,"Scratch space",11,"Helvetica-Bold")
    text(141,177,"Which lamps change between cues?",11,tint=soft)
    for y in (150,124,98):
        line(48,y,564,y)
    text(48,57,"POCKET STAGE  /  LOGIC SHEET",9,"Helvetica-Bold",tint=soft)
    c.showPage()
    c.save()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    build(p.parse_args().output)
