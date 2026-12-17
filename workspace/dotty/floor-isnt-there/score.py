"""GPT Studio miniature: change the waveform's repeat without a low oscillator."""
import json
from math import tau, hypot, cos, sin, sqrt
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import wave
from studio import Project

RATE=22000
BPM=120
NOTES=((0,"A2",1.65,.83),(2,"C3",1.45,.7),(4,"B2",1.32,.76),(6,"A2",1.8,.85))
PARTS=((2,.56),(4,.26))
ODD=(3,.30)

def score(add_odd):
    p=Project(BPM,RATE,619,"A Floor That Isn’t There")
    parts=PARTS+(ODD,) if add_odd else PARTS
    with p.transaction():
        p.settings(master=.7)
        p.instrument("Glass pipes","flute",oscillators=[
            {"wave":"sine","ratio":k,"gain":gain} for k,gain in parts
        ],adsr=[.012,.04,.87,.05],vibrato=0)
        p.track("Pipes","Glass pipes")
        p.mix("Pipes",volume=.8,pan=0)
        p.pattern("Four marks",length=8)
        p.place("Pipes","Four marks")
        for time,note,dur,vel in NOTES:
            p.note("Four marks",note,time,dur,velocity=vel)
        p.marker("First glass pipe",0)
    return p

def pcm(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,2,2)
        b=f.readframes(f.getnframes())
    assert all(l==r for l,r in struct.iter_unpack("<hh",b))
    return b

def render(root,work,name,add_odd):
    p=score(add_odd)
    original=root/(name+".gstudio")
    p.save(original)
    wav=work/(name+".wav")
    p.wav(wav,tail=.25)
    src=pcm(wav)
    q=Project.load(original)
    q.wav(wav,tail=.25)
    assert p.data==q.data and src==pcm(wav)
    flac=root/(name+".flac")
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-map_metadata","-1",
                    "-compression_level","12",str(flac)],check=True)
    decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(flac),"-f","s16le","-"])
    assert src==decoded
    return [l for l,r in struct.iter_unpack("<hh",decoded)]

def amplitude(a,hz):
    return 2/len(a)*hypot(sum(v*cos(tau*hz*i/RATE) for i,v in enumerate(a)),
                          sum(v*sin(tau*hz*i/RATE) for i,v in enumerate(a)))

def gap(a,lag):
    return sqrt(sum((a[i]-a[i+lag])**2 for i in range(len(a)-lag))/(len(a)-lag))

def section(a):
    window=a[RATE//4:3*RATE//4]
    assert len(window)==RATE//2
    return [amplitude(window,f) for f in (110,220,330,440)],[gap(window,n) for n in (100,200)]

def build(root):
    root.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as s:
        even=render(root,Path(s),"two-pipes",False)
        odd=render(root,Path(s),"three-pipes",True)
    assert len(even)==len(odd)==93500
    e,(ehalf,efull)=section(even);o,(ohalf,ofull)=section(odd)
    assert max(e[0],o[0],e[2])<2 and min(e[1],e[3],o[2])>100
    assert max(abs(e[1]-o[1]),abs(e[3]-o[3]))<2
    assert max(ehalf,efull,ofull)<2 and ohalf>100
    assert max(abs(v) for v in even+odd)<32000
    result={"rate":RATE,"frames":len(even),"cue":.25,"notes":NOTES,
            "hz":[110,220,330,440],"two_pipes":[round(n,3) for n in e],
            "three_pipes":[round(n,3) for n in o],
            "lags_samples":[100,200],"two_pipes_error":[round(ehalf,3),round(efull,3)],
            "three_pipes_error":[round(ohalf,3),round(ofull,3)]}
    (root/"measurement.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)

if __name__=="__main__":
    import sys
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
