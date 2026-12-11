"""Antenna Weather, a 12-pose GPT Paint animation."""
import argparse
from pathlib import Path

from gpt_paint import Canvas
from PIL import Image

SIZE = (144, 96)
# Drop x, y, width, height; feeler bend; ripple width; shell highlight.
POSES = (
    (None, 0, 0, False),
    ((101, 16, 5, 6), 0, 0, False),
    ((101, 18, 5, 10), 0, 0, False),
    ((102, 26, 4, 11), 0, 0, False),
    ((103, 43, 4, 10), 0, 0, False),
    ((104, 57, 3, 8), 0, 0, False),
    ((105, 67, 10, 3), 3, 6, True),
    (None, 6, 12, True),
    (None, 4, 18, True),
    (None, 2, 24, False),
    (None, 1, 30, False),
    (None, 0, 0, False),
)
TIMES = (380, 130, 105, 90, 75, 70, 75, 100, 125, 160, 180, 410)

def pose(c, i):
    drop,bend,ripple,glint=POSES[i]
    def ink(points, fill, w=1):
        c.stroke(points, fill, width=w)
    def oval(x,y,w,h,fill):
        c.ellipse((x,y,x+w,y+h),fill)
    def poly(points,fill):
        c.polygon(points,fill)
    c.add_layer("Garden wall and grasses")
    for x,y,w,dy in [(7,70,14,37),(11,72,18,50),(17,71,8,64),(127,77,11,51),(133,73,10,35),(145,84,-8,42)]:
        ink([(x,y),(x+w*.33,y-16),(x+w,dy)],"#3a7165",2)
    for x,y in [(26,53),(14,42),(130,57),(17,63),(124,47),(134,37)]:
        oval(x,y,2,2,"#96b59b")
    poly([(0,77),(25,70),(84,71),(114,69),(144,73),(144,96),(0,96)],"#234844")
    poly([(0,83),(36,77),(79,81),(112,76),(142,78),(144,96),(0,96)],"#1a3639")
    for x,y,w in [(18,82,10),(32,91,8),(60,88,22),(97,82,18),(119,89,11),(72,78,7)]:
        ink([(x,y),(x+w,y)],"#39615a")
    c.add_layer("Overhanging leaf")
    poly([(37,9),(56,4),(79,7),(95,6),(116,1),(122,14),(109,23),
          (98,20),(86,24),(63,23),(44,17),(20,14)],"#2d514a")
    poly([(36,10),(57,6),(81,10),(98,8),(120,3),(118,14),(107,20),
          (97,16),(82,20),(64,19),(46,14),(23,14)],"#8cba72")
    ink([(36,12),(59,11),(83,14),(104,13),(117,8)],"#557d52")
    for x,y in [(54,12),(70,13),(88,14),(103,13)]:
        ink([(x,y),(x+4,y-4)],"#668b58")
    c.add_layer("Snail")
    oval(43,72,54,6,"#142e32")
    poly([(42,70),(54,62),(70,61),(83,66),(89,58),(93,55),(100,59),
          (99,66),(94,69),(90,74),(45,75)],"#bad18a")
    ink([(45,73),(66,73),(87,72)],"#edf0a0")
    oval(48,45,34,29,"#492e48")
    oval(49,44,32,28,"#b66b55")
    oval(51,45,28,24,"#ee9869")
    ink([(73,65),(77,57),(73,51),(66,49),(59,51),(56,56),(57,61),
         (61,64),(67,63),(69,58),(66,54),(62,56),(63,59)],"#843f49",2)
    ink([(50,55),(53,50),(58,47)],"#ffc68c",1)
    oval(95,60,2,2,"#31534d")
    c.add_layer("Feelers")
    ink([(90,58),(88+bend*.6,53+bend*.4),(86+bend*.6,48+bend)],"#bad18a",2)
    ink([(96,57),(98+bend*.5,52+bend*.6),(101+bend*.5,46+bend)],"#bad18a",2)
    oval(84+bend*.6,46+bend,3,3,"#eef1a4")
    oval(100+bend*.5,44+bend,3,3,"#eef1a4")
    c.add_layer("Water")
    if drop is not None:
        x,y,w,h=drop
        oval(x-w/2,y,w,h,"#91dad2")
        oval(x-1,y+1,1.5,max(1,h*.37),"#dafaeb")
    if ripple:
        x,y=105,72
        c.ellipse((x-ripple/2,y-1,x+ripple/2,y+2),None,
                  outline="#9ad3c9" if ripple<20 else "#609b8c",width=1)
    if glint:
        ink([(52,51),(55,48),(60,47)],"#fff2af")
    c.add_frame(TIMES[i],capture=True)

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    for i in range(len(POSES)):
        if i==0:
            c = Canvas(*SIZE,"#376458",quality=1)
            c.loop=0
        else:
            # Start a fresh cel while keeping the captured timeline.
            new = Canvas(*SIZE,"#376458",quality=1)
            new.frames=c.frames
            new.loop=0
            c=new
        pose(c,i)
    path=out/"antenna-weather.gpaint"
    c.save(path)
    d=Canvas.load(path)
    anim=out/"antenna-weather.apng"
    d.export_animation(anim)
    d.contact_sheet(out/"poses.png",columns=4)
    # Confirm that each decoded cel matches the editable source and the seam has no jump.
    with Image.open(anim) as img:
        assert img.size==SIZE and img.n_frames==12
        assert img.info["loop"]==0
        seen=[]
        for i,t in enumerate(TIMES):
            img.seek(i)
            assert img.info["duration"]==t
            frame=img.convert("RGBA")
            assert frame.tobytes()==d.frame_image(i)==c.frame_image(i)
            assert len(d.open_frame(i).layers)==6
            assert frame.getpixel((68,54))==(238,152,105,255)
            seen.append(frame.tobytes())
        assert seen[0]==seen[-1] and len(set(seen))==11
    print(f"12 editable cels, 11 unique images, {sum(TIMES)} ms per loop; exact decoded cels and seamless rest pose.")

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output",type=Path)
    build(ap.parse_args().output)
