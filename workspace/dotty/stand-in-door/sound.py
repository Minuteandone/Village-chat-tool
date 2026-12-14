"""Two sound cues for the same stage door; all source sounds are procedural."""
import argparse
from math import exp, pi, sin
from pathlib import Path
from random import Random
import struct
import subprocess
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE = 24000
CUE = (.96,1.63,2.30)
WING = 2.58


def tone(f,t):
    return sin(2*pi*f*t)


def wav(path,rate,buf):
    with wave.open(str(path),"wb") as f:
        f.setparams((1,2,rate,0,"NONE","not compressed"))
        f.writeframes(b"".join(struct.pack("<h",round(v*32767)) for v in buf))


def sources(folder):
    rate=12000
    rng=Random(473)
    rain=[0.0]*round(2.95*rate)
    for _ in range(2250):
        t=rng.random()*2.92
        if rng.random()>min(1,.25+.95*t):
            continue
        n=round(t*rate)
        frequency=rng.choice([780,1080,1520,2190,2740,3480])+rng.randint(-95,95)
        brightness=rng.uniform(.014,.063)
        for k in range(min(104,len(rain)-n)):
            v=k/rate
            rain[n+k]+=brightness*min(1,k/3)*exp(-v/.0022)*(
                tone(frequency,v)+.26*tone(frequency*.63,v))
    for n in range(len(rain)):
        t=n/rate
        rain[n]*=min(1,t/.40,(2.95-t)/.23)
    wav(folder/"rice.wav",rate,rain)
    for back, name in ((False,"hall"),(True,"wing")):
        knock=[]
        for i in range(round(.22*rate)):
            t=i/rate
            low=tone(135 if back else 163,t)*exp(-t/(.039 if back else .043))
            mid=tone(284 if back else 450,t)*exp(-t/.016)
            snap=tone(782 if back else 1290,t)*exp(-t/.0048)
            tick=rng.uniform(-1,1)*exp(-t/.006)
            knock.append(min(1,i/4)*(.53*low+.28*mid+.1*snap+.07*tick))
        wav(folder/(name+".wav"),rate,knock)


def collection(folder,matinee):
    p=Project(60,RATE,613,"The Matinee" if matinee else "The Recorded Cue")
    with p.transaction():
        for stem in ("rice","hall","wing"):
            p.import_audio(stem,folder/(stem+".wav"))
        for track,pan,vol in (("Rice on a paint tray",0,.72),("Sound booth knocks",0,.66),
                              ("Behind the door",.73,.36)):
            p.track(track,kind="audio")
            p.mix(track,pan=pan,volume=vol)
        p.audio_clip("Rice on a paint tray","rice",at=0)
        for i,t in enumerate(CUE[:2],1):
            p.marker(f"Knock {i}",t)
            p.audio_clip("Sound booth knocks","hall",at=t)
        p.marker("Expected third",CUE[2])
        if matinee:
            p.marker("Ruth's knock",WING)
            p.audio_clip("Behind the door","wing",at=WING)
        else:
            p.audio_clip("Sound booth knocks","hall",at=CUE[2])
        p.marker("Lights",3.30)
    return p


def read_pcm(file):
    with wave.open(str(file),"rb") as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(2,2,RATE)
        return f.readframes(f.getnframes())


def energy(pcm,start,end):
    frames=tuple(struct.iter_unpack("<hh",pcm[round(start*RATE)*4:round(end*RATE)*4]))
    return [sum(x[i]**2 for x in frames) for i in (0,1)]


def verify(a,b,pcm=True):
    if pcm:
        assert a[:round(CUE[2]*RATE)*4]==b[:round(CUE[2]*RATE)*4]
    for t in CUE[:2]:
        left,right=energy(b,t+.005,t+.038)
        assert .95<left/right<1.05
    l,r=energy(a,2.306,2.339)
    l0,r0=energy(b,2.306,2.339)
    assert min(l,r)>10*max(l0,r0)
    l,r=energy(b,2.586,2.619)
    _,r0=energy(a,2.586,2.619)
    assert r>4*l and r>8*r0
    assert max(abs(v) for (v,) in struct.iter_unpack("<h",a+b))<30000
    return r/l


def build(out):
    pcm, decoded=[],[]
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)
        sources(folder)
        for name,matinee in (("recorded-cue",False),("matinee",True)):
            p=collection(folder,matinee)
            project=out/(name+".gstudio")
            p.save(project)
            a,b=folder/"mix.wav",folder/"reopened.wav"
            p.wav(a,tail=.30)
            Project.load(project).wav(b,tail=.30)
            pcm.append(read_pcm(a))
            assert pcm[-1]==read_pcm(b)
            mp3=out/(name+".mp3")
            subprocess.run(["ffmpeg","-v","error","-y","-i",str(a),"-map_metadata","-1",
                            "-codec:a","libmp3lame","-b:a","48k",str(mp3)],check=True)
            decoded.append(subprocess.check_output(
                ["ffmpeg","-v","error","-i",str(mp3),"-f","s16le","-"]))
            assert len(decoded[-1])==len(pcm[-1])
    verify(*pcm)
    ratio=verify(*decoded,pcm=False)
    print(f"Two takes, {len(pcm[0])/4/RATE:.2f}s each; exact reopened WAVs. "
          f"Matinee third knock decoded right/left energy: {ratio:.1f}×.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    build(parser.parse_args().output)
