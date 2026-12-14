"""Render two tunings of the same eight-second miniature in GPT Studio."""
from argparse import ArgumentParser
from math import cos, sin, pi
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import wave
from studio import Project

RATE=24000
TITLE="Snow in the Reed"
ET=440*2**((61-69)/12)
PURE=275
PHRASE=[
    (0,"E5",.52,.56),(.75,"C#5",.34,.51),(1.25,"B4",.44,.55),
    (1.875,"F#4",.36,.61),(2.5,"G#4",.24,.58),(3,"B4",.55,.45),
    (4,"A4",.62,.52),(4.75,"E4",.35,.40),
]


def make(pure):
    p=Project(120,RATE,2412,TITLE+(" / 5:4" if pure else " / equal"))
    tune=PURE/ET if pure else 1.0
    with p.transaction():
        p.settings(master=.85)
        p.instrument("Snow", "bell", oscillators=[
            dict(wave="sine",gain=.72),dict(wave="sine",ratio=2.01,gain=.23),
            dict(wave="sine",ratio=3.96,gain=.10),
        ],adsr=[.009,.25,.22,.31])
        p.instrument("Underfoot", "flute", oscillators=[
            dict(wave="sine",gain=.82),dict(wave="triangle",ratio=2,gain=.13),
        ],adsr=[.08,.22,.39,.24])
        p.instrument("Root reed", "flute", oscillators=[
            dict(wave="sine",gain=.58),dict(wave="sine",ratio=2,gain=.09),
            dict(wave="sine",ratio=5,gain=.31),
        ],adsr=[.18,.18,.91,.32],vibrato=0)
        p.instrument("Upper reed", "flute", oscillators=[
            dict(wave="sine",ratio=tune,gain=.53),dict(wave="sine",ratio=2*tune,gain=.11),
            dict(wave="sine",ratio=4*tune,gain=.31),
        ],adsr=[.18,.18,.91,.32],vibrato=0)
        for track,gain,pan in [("Snow",.43,.13),("Underfoot",.38,-.13),("Root reed",.47,0),("Upper reed",.47,0)]:
            p.track(track,track)
            p.mix(track,volume=gain,pan=pan)
        p.marker("Snow",0)
        p.marker("Two reeds enter",6)
        for start,pitch,duration,vel in PHRASE:
            p.melody("Snow",f"{pitch}:{duration}",at=start,velocity=vel)
        for start,notes,length in [(0,"F#3+A3",1.15),(1.5,"E3+B3",1.35),(3.25,"A2+E3",1.9)]:
            p.melody("Underfoot",f"{notes}:{length}",at=start,velocity=.55)
        p.melody("Root reed","A3:8.5",at=6,velocity=.65)
        p.melody("Upper reed","C#4:8.5",at=6,velocity=.65)
    return p


def pcm(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(2,2,RATE)
        return f.readframes(f.getnframes())


def amplitude(data,hz):
    # Probe a one-second section wholly inside the final sustain.
    frames=list(struct.iter_unpack("<hh",data))[4*RATE:5*RATE]
    re=im=0
    for i,(l,r) in enumerate(frames):
        z=(l+r)/65536 * (.5-.5*cos(2*pi*i/(RATE-1)))
        t=2*pi*hz*i/RATE
        re+=z*cos(t)
        im+=z*sin(t)
    return (re*re+im*im)**.5*4/RATE


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    cues=[]
    names=("equal","five-four")
    with TemporaryDirectory() as tmp:
        for name in names:
            path=out/(name+".gstudio")
            p=make(name=="five-four")
            p.save(path)
            q=Project.load(path)
            a=Path(tmp)/"source.wav"
            b=Path(tmp)/"reopened.wav"
            p.wav(a,tail=.72)
            q.wav(b,tail=.72)
            data=pcm(a)
            assert pcm(b)==data
            peak=max(abs(x) for row in struct.iter_unpack("<hh",data) for x in row)/32768
            assert .12<peak<.8,peak
            cues.append(data)
            mp3=out/(name+".mp3")
            subprocess.run(["ffmpeg","-v","error","-y","-i",str(a),"-map_metadata","-1",
                            "-codec:a","libmp3lame","-b:a","48k",str(mp3)],check=True)
            decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp3),"-f","s16le","-"])
            assert len(decoded)==len(data)
            for sample in (data,decoded):
                shared=amplitude(sample,1100)
                upper=amplitude(sample,4*ET)
                assert shared>.01,(name,shared,upper)
                if name=="equal":
                    assert .7<upper/shared<1.3,(name,shared,upper)
                else:
                    assert upper/shared<.025,(name,shared,upper)
            print(f"{name}: {len(data)/4/RATE:.2f}s, peak {peak:.3f}, 1100 Hz {shared:.4f}, {4*ET:.2f} Hz {upper:.4f} in decoded MP3")
        assert cues[0][:3*RATE*4]==cues[1][:3*RATE*4]
        assert cues[0][3*RATE*4:]!=cues[1][3*RATE*4:]
        print("First 3.00 seconds of PCM match exactly; both reopened scores match their originals.")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    build(parser.parse_args().out)
