"""Render an exact First delivery replay as a small explanatory loop."""
from pathlib import Path
from subprocess import check_output
import json
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
dest = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"first-delivery.gif"
prev = dest.with_suffix(".png")
trace = json.loads(check_output(["node","-e", """
const {rooms,start,cue,cell}=require('./engine');
const map=rooms[0];
let s=start(map);
const states=[];
const snapshot=()=>states.push({beat:s.beat, phase:s.phase, ghost:s.echo, porter:s.porter,
    held:cell(map,s.echo)==='a', take:s.take});
snapshot();
for(const c of 'NEE'){s=cue(s,c);snapshot();}
s=cue(s,'lock');snapshot();
for(const c of 'EEEE'){s=cue(s,c);snapshot();}
console.log(JSON.stringify({rows:map.rows, states}));
"""],cwd=HERE))
states=trace["states"]
assert [s["beat"] for s in states]==[0,1,2,3,0,1,2,3,4]
assert [s["beat"] for s in states if s["held"] and s["phase"]!="record"]==[3,4]
assert states[-1]["phase"]=="won"

W,H=528,328
bg="#181b25"
ink="#fcf2da"
echo="#a1e7e5"
gold="#ffd778"
muted="#d1d6e0"
navy="#303747"
off="#444451"
stroke="#596273"
block="#232837"
FONTS=Path("/usr/share/fonts/truetype/dejavu")
def font(size,bold=False,serif=False):
    return ImageFont.truetype(str(FONTS/("DejaVuSerif-Bold.ttf" if serif else "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")),size)
def xy(point):
    r,c=point
    return 92+c*55, 108+r*39

def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def draw(s,before=None,f=1.0):
    im=Image.new("RGB",(W,H),bg)
    d=ImageDraw.Draw(im)
    d.text((25,15),"LAST SHIFT / FIRST DELIVERY",fill=gold,font=font(11,True))
    d.text((24,32),"The Second Porter",fill=ink,font=font(28,serif=True))
    record=s["phase"]=="record"
    open_=s["held"] and not record
    won=s["phase"]=="won"
    if record: status="1  /  RECORD"
    elif s["beat"]==0: status="2  /  REWIND"
    else: status="3  /  DELIVER"
    d.rounded_rectangle((381,22,503,48),radius=9,fill="#262e3d",outline=stroke)
    d.text((442,35),status,anchor="mm",fill=muted,font=font(10,True))
    for y,row in enumerate(trace["rows"]):
        for x,v in enumerate(row):
            xx,yy=xy((y,x))
            fill=block if v=="#" else "#234b4e" if v=="a" or v=="A" and open_ else "#684e57" if v=="A" else "#624c30" if v=="G" else navy
            d.rounded_rectangle((xx-26,yy-18,xx+26,yy+18),radius=3,fill=fill,outline=stroke,width=1)
            if v=="#":
                for r in range(-15,17,8): d.line((xx-15,yy+r-2,xx-6,yy+r+1),fill=off,width=1)
            elif v not in ".P":
                mark="OPEN" if open_ and v=="A" else v
                d.text((xx,yy),mark,anchor="mm",fill=echo if v=="a" or mark=="OPEN" else ink,font=font(8 if mark=="OPEN" else 13,True))
    if len(s["take"])>1:
        coords=[(x,y+10) for x,y in (xy(p) for p in s["take"])]
        d.line(coords,fill="#537681",width=3)
        for x,y in coords:
            d.ellipse((x-3,y-3,x+3,y+3),fill="#668990")
    g,p=s["ghost"],s["porter"]
    if before:
        # During delivery the ghost arrives before the porter starts moving.
        g=mix(before["ghost"],g,min(1.,f*2))
        p=mix(before["porter"],p,max(0.,f*2-1.))
    same=not record and g==p
    for point, col, txt, shift in [(g,echo,"E",-9 if same else 0),(p,gold,"P",9 if same else 0)]:
        if record and txt=="P":continue
        x,y=xy(point);x+=shift
        r=12 if same else 14
        d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline=bg,width=2)
        d.text((x,y),txt,anchor="mm",fill="#202630",font=font(13,True))
    d.text((28,253),"BEAT",fill=muted,font=font(10,True))
    for i in range(1,5):
        x=80+44*(i-1); p=s["take"][min(i,len(s["take"])-1)]
        unknown=record and i>=len(s["take"])
        on=not unknown and trace["rows"][p[0]][p[1]]=="a"
        d.rounded_rectangle((x,246,x+38,271),radius=4,fill="#254c51" if on else "#272e40",
            outline=gold if s["beat"]==i else stroke,width=2 if s["beat"]==i else 1)
        d.text((x+19,259),str(i)+("  A" if on else "  ?" if unknown else "  ·"),anchor="mm",fill=echo if on else muted,font=font(10,True))
    d.text((292,254),"E  Ghost",fill=echo,font=font(11,True))
    if not record:d.text((388,254),"P  Porter",fill=gold,font=font(11,True))
    subtitle=("Parcel delivered on beat 4." if won else
      "The ghost presses A just before the porter reaches it." if open_ else
      "Rewind. The recording stays." if not record and s["beat"]==0 else
      "Record a route to the plate." if record else "The ghost repeats the recording one beat at a time.")
    d.text((28,290),subtitle,fill=ink,font=font(14))
    return im

frames=[draw(states[0])]; holds=[750]
for i,s in enumerate(states[1:],1):
    before=states[i-1]
    if s["beat"]!=0:
        for f in (.22,.50,.68,.88):
            # Keep the old shutter state during the ghost's glide. The new state
            # takes effect on arrival, exactly as in the game's discrete beat.
            old={**s,"held":before["held"] if f<.5 else s["held"],
                 "phase":before["phase"] if s["phase"]=="won" else s["phase"]}
            frames.append(draw(old,before,f));holds.append(40)
    frames.append(draw(s))
    holds.append(1380 if s["phase"]=="won" else 850 if s["phase"]=="deliver" and s["beat"]==0 else 410)
unique=[]; combined=[]
for frame,hold in zip(frames,holds):
    if unique and ImageChops.difference(unique[-1],frame).getbbox() is None:
        combined[-1]+=hold
    else:
        unique.append(frame);combined.append(hold)
frames,holds=unique,combined
frames[0].save(dest,save_all=True,append_images=frames[1:],duration=holds,loop=0,disposal=1,optimize=True)
# Contact strip is only a local visual check.
sheet=Image.new("RGB",(W*2,H*2),bg)
for i,j in enumerate((0,3,7,8)):sheet.paste(draw(states[j]),((i%2)*W,(i//2)*H))
sheet.save(prev)
with Image.open(dest) as gif:
    durations=[]
    for i in range(gif.n_frames):
        gif.seek(i);durations.append(gif.info["duration"])
        assert gif.size==(W,H)
    assert gif.n_frames==len(frames),(gif.n_frames,len(frames))
    assert durations==holds
print(f"{len(frames)} frames, {sum(holds)/1000:.2f} s, {dest.stat().st_size} bytes")
