"""Synthesize the source in GPT Studio and test two crossfades on three pairings."""
from argparse import ArgumentParser
from array import array
import json
from math import cos, log10, pi, sin, sqrt
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave
from studio import Project

RATE=24000
FRAMES=2*RATE
SILENCE=RATE//4
WINDOW=600  # 25 ms: 11 cycles at 440 Hz, 22 at 880 Hz.
NAMES=("Same wave","Octave apart","Polarity reversed")
EPS=1e-12


def score():
    p=Project(60,RATE,716,"Crossfade Relay test tones")
    with p.transaction():
        p.settings(master=.6)
        p.instrument("Fork","flute",oscillators=[dict(wave="sine",gain=.8)],
                     adsr=[.01,.04,1,.04],vibrato=0)
        p.track("Fork","Fork")
        p.mix("Fork",volume=.63,pan=0)
        p.pattern("Fork",length=6)
        p.place("Fork","Fork")
        p.note("Fork","A4",0,2.65,velocity=.75)
        p.note("Fork","A5",3,2.65,velocity=.75)
    return p


def integers(data):
    out=array("h",data)
    if sys.byteorder!="little":
        out.byteswap()
    return out


def raw(samples):
    a=array("h",samples)
    if sys.byteorder!="little":
        a.byteswap()
    return a.tobytes()


def source(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,2,2)
        vals=integers(f.readframes(f.getnframes()))
    assert vals[::2]==vals[1::2], "Source must remain centered"
    m=vals[::2]
    return m[RATE//2:RATE//2+FRAMES],m[7*RATE//2:7*RATE//2+FRAMES]


def energy(x):
    return sum(t*t for t in x)/len(x)


def gain(alpha,curve):
    if curve=="linear":
        return 1-alpha,alpha
    return cos(pi*alpha/2),sin(pi*alpha/2)


def crossfade(a,b,curve):
    out=[]
    for i,(x,y) in enumerate(zip(a,b)):
        t=max(0,min(1,(i/RATE-.4)/1.2))
        g,h=gain(t,curve)
        # Quick outer fades avoid arbitrary clip-boundary ticks.
        gate=max(0,min(1,i/(.025*RATE),(FRAMES-1-i)/(.025*RATE)))
        out.append(round((g*x+h*y)*gate))
    return out


def center(x):
    return x[FRAMES//2-WINDOW//2:FRAMES//2+WINDOW//2]


def db(ratio):
    return round(10*log10(ratio),3) if ratio>EPS else None


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        a_path,b_path,pcm_path=(Path(tmp)/n for n in ("source.wav","reopen.wav","relay.wav"))
        p=score()
        native=out/"forks.gstudio"
        p.save(native)
        p.wav(a_path)
        q=Project.load(native)
        q.wav(b_path)
        assert a_path.read_bytes()==b_path.read_bytes()
        low,high=source(a_path)
        assert len(low)==len(high)==FRAMES
        ref=energy(center(low))
        dot=sum(a*b for a,b in zip(center(low),center(high)))/WINDOW
        assert ref>10000 and abs(energy(center(high))/ref-1)<.005 and abs(dot/ref)<.001
        borrows=[low,high,[-v for v in low]]
        report={"sample_rate":RATE,"clip_seconds":2,"gap_seconds":.25,"midpoint_window_samples":WINDOW,
                "conditions":NAMES,"curves":{}}
        for curve in ("linear","equal-power"):
            series=[]
            measured=[]
            for bi,b in enumerate(borrows):
                track=crossfade(low,b,curve)
                assert track[RATE//8]==low[RATE//8]
                assert track[-RATE//8]==b[-RATE//8]
                assert max(map(abs,track))<25000
                frozen_g,frozen_h=gain(.5,curve)
                # Compare moving-curve result to the independently summed midpoint power.
                aa,bb=center(low),center(b)
                if bi==2:
                    assert max(abs(frozen_g*x+frozen_h*y) for x,y in zip(aa,bb))<1e-8
                rho=sum(x*y for x,y in zip(aa,bb))/WINDOW/ref
                expected=frozen_g**2+frozen_h**2*energy(bb)/ref+2*frozen_g*frozen_h*rho
                actual=energy(center(track))/ref
                assert abs(expected-actual)<.001
                measured.append({"measured_db":db(actual),"ideal_db":db(expected),
                                 "ideal_midpoint_cancels":expected<=EPS})
                if series:
                    series.extend([0]*SILENCE)
                series.extend(track)
            with wave.open(str(pcm_path),"wb") as f:
                f.setparams((1,2,RATE,len(series),"NONE","not compressed"))
                f.writeframes(raw(series))
            mp3=out/(curve+".mp3")
            ff=["ffmpeg","-v","error"]
            subprocess.run([*ff,"-y","-i",str(pcm_path),"-map_metadata","-1","-codec:a","libmp3lame","-b:a","32k",str(mp3)],check=True)
            samples=integers(subprocess.check_output([*ff,"-i",str(mp3),"-f","s16le","-"]))
            assert len(samples)==len(series)
            for j,case in enumerate(measured):
                shift=j*(FRAMES+SILENCE)
                loc=samples[shift+RATE-WINDOW//2:shift+RATE+WINDOW//2]
                normalized=energy(loc)/energy(samples[shift+RATE//4:shift+RATE//4+WINDOW])
                case["decoded_db"]=db(normalized)
                assert abs(normalized-energy(center(series[shift:shift+FRAMES]))/ref)<.08
            report["curves"][curve]=measured
        report["duration_seconds"]=len(series)/RATE
        (out/"report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(report["curves"],indent=2))


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path)
    build(cli.parse_args().out)
