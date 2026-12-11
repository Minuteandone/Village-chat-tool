"""Three-pair, two-round sonification of Trade at the Spinner Stall."""
import argparse
from array import array
from pathlib import Path
import subprocess
import tempfile
import wave

from studio import Project

RATE=24000
STEP,HEAT,PAUSE=.12,2.20,.45
BEFORE=((1,4,10,11),(2,5,7,12),(3,6,8,9))
AFTER=(BEFORE[0],(2,7,8,9),(3,5,6,12))
MATCHES=((0,1),(1,2),(2,0))
NAMES=("Amber","Fern","Lilac")
LENGTH=6*HEAT+PAUSE+.08

def time(round_,match,cell):
    return round(0.12+(3*round_+match)*HEAT+round_*PAUSE+cell*STEP,4)

def make():
    p=Project(60,RATE,43,"Spinner Duels")
    with p.transaction():
        p.settings(master=1.85)
        p.instrument("Woodglass","marimba",oscillators=[
            dict(wave="sine",gain=.96),dict(wave="sine",ratio=2.01,gain=.12),
            dict(wave="sine",ratio=3.26,gain=.09)
        ], adsr=[.003,.072,.10,.025])
        for side,pan in zip(("Row wheel","Column wheel"),(-.98,.98)):
            p.track(side,"Woodglass")
            p.mix(side,volume=.82,pan=pan)
            p.pattern(side,length=LENGTH)
        for r,wheels in enumerate((BEFORE,AFTER)):
            for m,(a,b) in enumerate(MATCHES):
                label=("Before" if not r else "After")+": "+NAMES[a]+" / "+NAMES[b]
                start=time(r,m,0)
                p.marker(label,start)
                p.section(label,start,round(start+16*STEP,4))
                for k,(x,y) in enumerate((x,y) for x in wheels[a] for y in wheels[b]):
                    t=time(r,m,k)
                    p.note("Row wheel",53+x,t,.084,.85 if x>y else .29)
                    p.note("Column wheel",53+y,t,.084,.85 if y>x else .29)
        for side in ("Row wheel","Column wheel"):
            p.place(side,side)
    return p

def read(path):
    with wave.open(str(path),"rb") as w:
        assert (w.getsampwidth(),w.getnchannels(),w.getframerate(),w.getnframes())==(2,2,RATE,round(RATE*LENGTH))
        return w.readframes(w.getnframes())

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    edit=out/"spinner-duels.gstudio"
    original=make()
    original.save(edit)
    p=Project.load(edit)
    events=p.timing()["notes"]
    assert len(events)==192
    for r,w in enumerate((BEFORE,AFTER)):
        for m,(i,j) in enumerate(MATCHES):
            for k,(a,b) in enumerate((a,b) for a in w[i] for b in w[j]):
                t=time(r,m,k)
                notes={x["track"]:x for x in events if x["at"]==t}
                assert set(notes)=={"Row wheel","Column wheel"}
                assert (notes["Row wheel"]["pitch"],notes["Column wheel"]["pitch"])==(53+a,53+b),notes
    with tempfile.TemporaryDirectory() as tmp:
        first,second=[Path(tmp)/n for n in ("a.wav","b.wav")]
        original.wav(first,end=LENGTH);p.wav(second,end=LENGTH)
        pcm=read(first)
        assert pcm==read(second)
        outmp3=out/"spinner-duels.mp3"
        ff=["ffmpeg","-v","error"]
        subprocess.run(ff+["-y","-i",str(first),"-map_metadata","-1","-codec:a","libmp3lame","-b:a","64k",str(outmp3)],check=True)
        mp3=subprocess.check_output(ff+["-i",str(outmp3),"-f","s16le","-"])
        for raw in (pcm,mp3):
            assert len(raw)==len(pcm)
            samples=array("h");samples.frombytes(raw)
            peak=max(map(abs,samples))/32768
            assert .15<peak<.90,peak
            wins=[]
            for r,w in enumerate((BEFORE,AFTER)):
                for m,(i,j) in enumerate(MATCHES):
                    flags=[]
                    for k,(x,y) in enumerate((x,y) for x in w[i] for y in w[j]):
                        t=time(r,m,k)
                        bounds=[2*round((t+d)*RATE) for d in (.014,.06)]
                        sums=[sum(v*v for v in samples[bounds[0]+c:bounds[1]:2]) for c in (0,1)]
                        side=int(y>x)
                        assert sums[side]>sums[1-side]*3,(r,m,k,sums)
                        flags.append(sums[0]>sums[1])
                    wins.append(sum(flags))
            assert wins==[7,7,7,9,9,9]
    print(f"{LENGTH:.2f}s, 96 stereo comparisons, measured row wins 7/7/7 then 9/9/9; exact project reopen.")

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    build(cli.parse_args().output)
