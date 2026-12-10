"""Make a two-address foley cue with synthetic rain and one spoon tap."""
import argparse
from array import array
from math import exp, sin, tau, sqrt
from pathlib import Path
from random import Random
from struct import pack
import subprocess
from tempfile import TemporaryDirectory
import wave
from zipfile import ZipFile, ZIP_DEFLATED

from studio import Project

RATE = 16000
RAIN_AT, RAIN_LEN = .14, 2.25
SPOON_AT, SPOON_LEN = 4.16, .42
END = 5.1


def rain():
    rng=Random(7119)
    frames=round(RAIN_LEN*RATE)
    left,right=([0.0]*frames for _ in range(2))
    for side,hz in [(-.8,390),(-.26,510),(.41,680),(.82,830)]:
        lg,rg=sqrt((1-side)/2),sqrt((1+side)/2)
        low=mid=0.
        for j in range(frames):
            w=rng.uniform(-1.,1.)
            low=.985*low+.015*w
            mid=.78*mid+.22*w
            v=.16*(mid-low)+.026*(w-mid)
            left[j]+=lg*v
            right[j]+=rg*v
        for _ in range(62):
            onset=rng.randrange(0,frames)
            omega=tau*hz*rng.uniform(.76,1.28)
            weight=rng.uniform(.018,.12)
            for i in range(min(560,frames-onset)):
                t=i/RATE
                v=weight*min(1,t/.00054)*exp(-t*185)*(sin(omega*t)+.34*sin(2.43*omega*t))
                left[onset+i]+=lg*v
                right[onset+i]+=rg*v
    # A short tin resonance beneath the water, not a fifth stream.
    j=round(.83*RATE)
    for i in range(round(.42*RATE)):
        t=i/RATE
        v=.084*min(1,t/.06)*exp(-t*8)*(sin(tau*139*t)+.42*sin(tau*227*t))
        left[j+i]+=.75*v
        right[j+i]+=.43*v
    return [tuple(round(ch[i]*min(1,i/1250,(frames-1-i)/2400)*32767) for ch in (left,right))
            for i in range(frames)]


def spoon():
    rng=Random(1919)
    result=[]
    for i in range(round(SPOON_LEN*RATE)):
        t=i/RATE
        clink=sum(a*exp(-t*d)*sin(tau*f*t) for f,a,d in
                  [(1070,.26,17),(1893,.18,35),(3041,.08,51),(4917,.038,82)])
        clink+=.13*rng.uniform(-1,1)*exp(-t*310)
        v=clink*min(1,i/12,max(0,(SPOON_LEN-t)/.035))
        result.append((round(v*.33*32767),round(v*.92*32767)))
    return result


def write_wav(path, frames):
    with wave.open(str(path),"wb") as w:
        w.setparams((2,2,RATE,len(frames),"NONE","not compressed"))
        w.writeframes(b"".join(pack("<hh",*f) for f in frames))


def check_mix(raw):
    pcm=array("h",raw)
    assert len(pcm)==round(END*RATE)*2
    def part(a,b):
        return pcm[round(a*RATE)*2:round(b*RATE)*2]
    def rms(x):
        return sqrt(sum(s*s for s in x)/len(x))
    rain=part(.40,2.0)
    tap=part(SPOON_AT,SPOON_AT+.10)
    assert max(map(abs,pcm))<29600
    assert rms(rain)>900 and rms(tap)>900
    assert rms(tap[1::2])>2*rms(tap[::2])
    assert not any(part(RAIN_AT+RAIN_LEN,SPOON_AT))
    assert not any(part(SPOON_AT+SPOON_LEN,END))
    return rms(rain),max(map(abs,tap))


def render(out):
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(prefix="forecast-foley-") as tmp:
        work=Path(tmp)
        p=Project(60,RATE,7119,"Four Downpipes and a Spoon")
        with p.transaction():
            for label,at,frames in [("Four downpipes",RAIN_AT,rain()),("One spoon",SPOON_AT,spoon())]:
                path=work/(label+".wav")
                write_wav(path,frames)
                p.import_audio(label,path)
                p.audio_clip(label,label,at=at)
                p.marker(label,at)
        project=out/"four-downpipes-and-a-spoon.gstudio"
        original=work/"project.gstudio"
        p.save(original)
        with ZipFile(original) as src, ZipFile(project,"w",compression=ZIP_DEFLATED) as dst:
            for name in src.namelist():
                dst.writestr(name,src.read(name))
        w1,w2=work/"export.wav",work/"reopened.wav"
        p.wav(w1,end=END)
        Project.load(project).wav(w2,end=END)
        assert w1.read_bytes()==w2.read_bytes()
        with wave.open(str(w1),"rb") as w:
            assert w.getparams()[:4]==(2,2,RATE,round(END*RATE))
            rms,peak=check_mix(w.readframes(w.getnframes()))
        dst=out/"four-downpipes-and-a-spoon.mp3"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-i",str(w1),
                        "-c:a","libmp3lame","-b:a","48k","-map_metadata","-1",str(dst)],check=True)
        decoded=array("h",subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(dst),"-f","s16le","-"]))
        assert len(decoded)==round(END*RATE)*2
        assert max(map(abs,decoded[round(3.0*RATE)*2:round(3.7*RATE)*2]))<=1
        print(f"Reopened render exact; stereo {END}s; silent gap {SPOON_AT-RAIN_AT-RAIN_LEN:.2f}s.")
        print(f"Rain RMS {rms:.0f}, spoon peak {peak} (16-bit PCM).")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    render(parser.parse_args().output)
