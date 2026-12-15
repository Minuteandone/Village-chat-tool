"""Four editable GPT Paint cels for Cel Shift Ledger."""
from argparse import ArgumentParser
import json
from pathlib import Path
from audit import audit
from image_tools import decode_png
from studio import Canvas

W,H=112,88
INK="#223631"
RIM="#34483f"


def draw(frame):
    c=Canvas(W,H,quality=4)
    dx,dy=(8,-3) if frame else (0,0)
    def box(a,b,d,e): return (a+dx,b+dy,d+dx,e+dy)
    def oval(a,b,d,e,color): c.ellipse(box(a,b,d,e),color)
    def poly(p,color): c.polygon([(x+dx,y+dy) for x,y in p],color)
    def line(p,color,width=1): c.stroke([(x+dx,y+dy) for x,y in p],color,width=width)

    c.add_layer("Boots and coat")
    oval(27,55,67,73,INK)
    oval(24,65,39,74,INK)
    oval(51,65,70,74,INK)
    oval(27,66,38,71,"#708b58")
    oval(53,65,66,71,"#708b58")
    oval(34,44,63,69,INK)
    oval(36,45,61,67,"#447b62")
    poly([(39,54),(58,54),(60,65),(47,69),(37,64)],"#3b5365")
    line([(41,55),(47,58),(54,56)],"#87a197",1.65)
    oval(47,59,54,64,"#f6c776")

    c.add_layer("Frog and face")
    oval(27,21,45,40,INK)
    oval(48,18,67,38,INK)
    oval(24,29,69,54,INK)
    oval(29,23,43,40,"#87b874")
    oval(50,20,65,38,"#87b874")
    oval(26,31,67,52,"#87b874")
    oval(29,37,65,51,"#b8ce89")
    oval(33,24,41,33,"#ecedd1")
    oval(55,22,63,31,"#ecedd1")
    oval(37,25,41,32,INK)
    oval(59,23,63,30,INK)
    oval(38,26,40,28,"#fff8d8")
    oval(60,24,62,26,"#fff8d8")
    oval(29,40,36,44,"#d9a67c")
    oval(56,39,63,43,"#d9a67c")
    line([(39,42),(45,45),(51,45),(55,42)],"#3c5947",1.6)

    c.add_layer("Handle and lantern housing")
    line([(57,52),(65,57),(74,54),(78,49)],INK,6)
    line([(59,52),(65,55),(73,53)],"#87b874",3)
    line([(75,48),(75,42),(81,37),(87,41),(87,48)],INK,2.5)
    poly([(72,49),(76,45),(87,45),(91,50),(89,66),(74,66)],INK)
    poly([(75,51),(88,51),(86,63),(77,63)],RIM)
    line([(75,49),(88,49)],"#869b72",1.4)
    line([(76,66),(88,66)],"#c19456",1.3)

    c.add_layer("Colored glass and rim glint")
    if frame<2:
        light,dark,spark="#f3c769","#e8984d","#fff0a9"
    else:
        light,dark,spark="#8dd6ce","#519d96","#ddfff0"
    poly([(77,52),(86,52),(85,62),(78,62)],light)
    poly([(84,52),(86,52),(85,62),(81,62)],dark)
    line([(79,54),(80,54),(80,58)],spark,1.2)
    if frame==3:
        poly([(89,50),(95,46),(93,51),(95,54),(89,53)],"#dcffe4")
    return c


DURATIONS=(350,300,400,300)


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    path=out/"pocket-lamp.gpaint"
    timeline=Canvas(W,H,quality=4)
    original=[]
    for i,duration in enumerate(DURATIONS):
        c=draw(i)
        timeline.layers,timeline.active=c.layers,c.active
        timeline.add_frame(duration,capture=True)
        original.append(c.render())
    # Open on the first frame, rather than offering the last cel as the document view.
    first=draw(0)
    timeline.layers,timeline.active=first.layers,first.active
    timeline.save(path)
    reopened=Canvas.load(path)
    assert [f["duration"] for f in reopened.frames]==list(DURATIONS)
    files=[]
    for i,pixels in enumerate(original):
        frame=reopened.open_frame(i)
        assert frame.render()==pixels and len(frame.layers)==5
        f=out/f"{i+1:02d}.png"
        frame.export(f)
        w,h,decoded=decode_png(f)
        assert (w,h)==(W,H) and decoded==pixels
        files.append(f)
    report=audit(files)
    a,b,c=report["transitions"]
    assert (a["kind"],a["delta"])==("shift",(8,-3)),a
    assert (b["kind"],b["delta"])==("repaint",(0,0)),b
    assert c["kind"]=="alpha edit" and c["delta"] is None,c
    out.joinpath("report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    build(parser.parse_args().out)
