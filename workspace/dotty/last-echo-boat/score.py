"""Make a stereo ferry-bell miniature and an exact mono fold of its WAV."""
import argparse
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE = 24000
# One beat per second. These times are musical staging, not field measurements.
STRIKES = (0.24, 0.88)
DELAYS = (0.64, 1.37)
TRACKS = ("Bell at the rail", "Quarry face", "Deep cut")


def make():
    p = Project(60, RATE, 602, "The Last Echo Boat")
    with p.transaction():
        p.settings(master=.88)
        for name, highs, release in (
            ("Bell", (0.27, 0.20, 0.070), .29),
            ("Quarry", (0.22, 0.13, 0.026), .24),
            ("Cut", (0.14, 0.06, 0.007), .28),
        ):
            p.instrument(name, "bell", oscillators=[
                dict(wave="sine", gain=.73, ratio=1),
                dict(wave="sine", gain=highs[0], ratio=1.63),
                dict(wave="sine", gain=highs[1], ratio=2.43),
                dict(wave="sine", gain=highs[2], ratio=4.16),
            ], adsr=[.005,.14,.13,release])
        for name, inst, pan, gain, delay, duration in zip(
            TRACKS, ("Bell","Quarry","Cut"), (0,-.82,.85), (.73,.50,.42),
            (0,*DELAYS), (.23,.18,.20),
        ):
            p.track(name,inst)
            p.mix(name,pan=pan,volume=gain)
            for i,t in enumerate(STRIKES,1):
                at=round(t+delay,2)
                p.marker(f"{name} {i}", at)
                p.melody(name,f"D4:{duration}",at=at,velocity=(.72 if i==1 else .82))
    return p


def read_pcm(path, channels):
    with wave.open(str(path),"rb") as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate()) == (channels,2,RATE)
        return f.readframes(f.getnframes())


def mono_pcm(stereo):
    return b"".join(struct.pack("<h",round((l+r)/2)) for l,r in struct.iter_unpack("<hh",stereo))


def window(data, channels, a, b):
    return list(struct.iter_unpack("<"+"h"*channels, data[round(a*RATE)*channels*2:round(b*RATE)*channels*2]))


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    p=make()
    project=out/"echo-boat.gstudio"
    p.save(project)
    q=Project.load(project)
    assert len(q.timing()["notes"])==6
    with TemporaryDirectory() as tmp:
        a,b,m=(Path(tmp)/n for n in ("boat.wav","reopened.wav","museum.wav"))
        p.wav(a,tail=.80)
        q.wav(b,tail=.80)
        pcm=read_pcm(a,2)
        assert read_pcm(b,2)==pcm
        with wave.open(str(m),"wb") as fp:
            fp.setparams((1,2,RATE,0,"NONE","not compressed"))
            fp.writeframes(mono_pcm(pcm))
        fold=read_pcm(m,1)
        for idx,(l,r) in enumerate(struct.iter_unpack("<hh",pcm)):
            assert struct.unpack_from("<h",fold,2*idx)[0]==round((l+r)/2)
        assert max(abs(y) for lr in struct.iter_unpack("<hh",pcm) for y in lr)<24000
        for src,name,channels in ((a,"from-the-boat",2),(m,"museum-speaker",1)):
            target=out/(name+".mp3")
            subprocess.run(["ffmpeg","-v","error","-y","-i",str(src),"-map_metadata","-1",
                            "-codec:a","libmp3lame","-b:a","48k",str(target)],check=True)
            decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(target),"-f","s16le","-"])
            assert len(decoded)//(2*channels)==len(pcm)//4
            assert max(abs(x[0]) for x in window(decoded,channels,2.27,2.38))>180
            assert max(abs(x[0]) for x in window(decoded,channels,0,.16))<10
            if channels==2:
                for start,end,side in ((.28,.36,None),(1.45,1.54,0),(2.27,2.38,1)):
                    frames=window(decoded,2,start,end)
                    e=[sum(f[i]**2 for f in frames) for i in range(2)]
                    if side is None:
                        assert .95<e[0]/e[1]<1.05,e
                    else:
                        assert e[side]>4*e[1-side],e
        print(f"{len(pcm)//4} frames / {len(pcm)/4/RATE:.3f}s; WAV round-trip, exact mono fold, and MP3 sides checked.")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=Path(__file__).resolve().parent)
    build(parser.parse_args().out)
