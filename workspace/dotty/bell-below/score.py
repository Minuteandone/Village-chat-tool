"""An original two-take bell phrase using editable GPT Studio tracks."""
from argparse import ArgumentParser
from math import cos, sin, pi
from pathlib import Path
from struct import iter_unpack
from subprocess import run, check_output
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE=24000
PHRASE=[(0,"D4",.73,.66),(.85,"F4",.61,.54),(1.62,"C4",.53,.57),
        (2.30,"G3",.48,.54),(3.1,"B3",.56,.46),(4,"A3",3.2,.71)]


def score(root,upper=True):
    title="The Bell Below the Bell / "+("with 1×" if root else "upper partials only")
    p=Project(80,RATE,1512,title)
    with p.transaction():
        p.settings(master=.76)
        partials=[dict(wave="sine",ratio=i,gain=g) for i,g in [(2,.50),(3,.33),(4,.20),(5,.10)]]
        p.instrument("Upper bronze","flute",oscillators=partials,adsr=[.025,.3,.65,.34],vibrato=0)
        p.instrument("Bottom bronze","flute",oscillators=[dict(wave="sine",gain=.28)],
                     adsr=[.025,.3,.65,.34],vibrato=0)
        for track,volume in [("Upper bronze",.7 if upper else 0),("Bottom bronze",.7 if root else 0)]:
            p.track(track,track)
            p.mix(track,volume=volume,pan=0)
            for at,pitch,length,vel in PHRASE:
                p.melody(track,f"{pitch}:{length}",at=at,velocity=vel)
        p.marker("Six strokes",0)
        p.marker("Final A3 reference",4)
    return p


def pcm(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,2,2)
        return f.readframes(f.getnframes())


def amp(data,hz):
    portion=data[round(3.7*RATE)*4:round(4.7*RATE)*4]
    assert len(portion)==RATE*4
    a=b=0
    for i,(l,r) in enumerate(iter_unpack("<hh",portion)):
        x=(l+r)/65536*(.5-.5*cos(2*pi*i/(RATE-1)))
        t=2*pi*i*hz/RATE
        a+=x*cos(t)
        b+=x*sin(t)
    return 4*(a*a+b*b)**.5/RATE


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    full,mixes={},{}
    with TemporaryDirectory() as temp:
        tmp=Path(temp)
        root_wav=tmp/"root.wav"
        score(True,False).wav(root_wav,tail=.6)
        low=pcm(root_wav)
        for root,name in [(True,"with-bottom"),(False,"without-bottom")]:
            native=out/(name+".gstudio")
            p=score(root)
            p.save(native)
            a=tmp/"source.wav"
            b=tmp/"reopened.wav"
            p.wav(a,tail=.6)
            Project.load(native).wav(b,tail=.6)
            full[root]=pcm(a)
            assert full[root]==pcm(b)
            mp3=out/(name+".mp3")
            run(["ffmpeg","-v","error","-y","-i",str(a),"-map_metadata","-1","-codec:a","libmp3lame",
                 "-b:a","48k",str(mp3)],check=True)
            mixes[root]=check_output(["ffmpeg","-v","error","-i",str(mp3),"-f","s16le","-"])
            assert len(mixes[root])==len(full[root])
        for name,data in [("WAV PCM",full),("decoded MP3",mixes)]:
            a,b=data[True],data[False]
            assert 5.5<len(a)/4/RATE<6.3
            bands=tuple((f,amp(a,f),amp(b,f)) for f in [220,440,660,880,1100])
            f,with_root,without_root=bands[0]
            assert with_root>.018 and without_root<with_root*.015,bands
            for _,x,y in bands[1:]:
                assert x>.006 and .92<y/x<1.08,bands
            print(name,"Hz / with / without:",[(f,round(x,6),round(y,6)) for f,x,y in bands])
        assert len(low)==len(full[True])==len(full[False])
        residual=max(abs(x[0]-y[0]-z[0]) for x,y,z in zip(*(iter_unpack("<h",d) for d in (full[True],full[False],low))))
        assert residual<=2,residual
        peak=max(abs(x) for (x,) in iter_unpack("<h",full[True]))/32768
        assert .09<peak<.85,peak
        print(f"{len(low)/4/RATE:.2f}s per take; peak {peak:.3f}; only root track changes ({residual} PCM steps).")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    build(p.parse_args().out)
