"""Build an editable GPT Studio sound prop and two matching recordings."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
import wave

from studio import Project


RATE = 24000
# Tempo 60 makes positions equal to elapsed seconds.
FIRST, SECOND, LAST = .24, .36, .59
LENGTH = 1.25


def score():
    p = Project(60, RATE, 712, "Platform Two")
    with p.transaction():
        p.settings(master=.70)
        p.instrument("Dry contact", "marimba", oscillators=[
            dict(wave="triangle", gain=.65), dict(wave="sine", gain=.5, ratio=3.21),
            dict(wave="sine", gain=.31, ratio=8.37),
        ], adsr=[.001,.012,.04,.012])
        p.instrument("Bright tail", "bell", oscillators=[
            dict(wave="sine", gain=.75), dict(wave="sine", gain=.20, ratio=2.74),
            dict(wave="sine", gain=.13, ratio=4.11),
        ], adsr=[.001,.09,.33,.24])
        p.track("Contact","Dry contact"); p.mix("Contact",volume=.53)
        p.track("Ring","Bright tail"); p.mix("Ring",volume=.25)
        for offset in (0, 2):
            p.section("A" if offset == 0 else "B",offset,offset+LENGTH)
            for at,note,velocity in [(FIRST,"D5",.53),(SECOND,"E5",.43),(LAST,"B3",.71)]:
                p.melody("Contact",f"{note}:.014",at=offset+at,velocity=velocity)
        p.melody("Ring","G6:.20",at=LAST,velocity=.64)
    return p


def render(p, path):
    p.wav(path,tail=.5)
    with wave.open(str(path),"rb") as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate()) == (2,2,RATE)
        return f.readframes(f.getnframes())


def part(data, start, stop):
    return data[round(start*RATE)*4:round(stop*RATE)*4]


def peak(data):
    return max(abs(x) for x, in struct.iter_unpack("<h",data))


def verify(a,b):
    assert len(a) == len(b) == round(LENGTH*RATE)*4
    assert a != b
    assert part(a,0,LAST) == part(b,0,LAST)
    for c in (a,b):
        assert peak(part(c,0,.22)) == 0
        assert peak(part(c,.27,.34)) == 0
        assert peak(part(c,.40,.57)) == 0
        assert peak(c) < 28000
        for x in (FIRST,SECOND,LAST):
            assert peak(part(c,x,x+.012)) > 100
    assert peak(part(a,.69,.80)) > 80
    assert peak(part(b,.69,.80)) == 0
    assert peak(part(a,1.11,1.20)) == 0


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    p=score()
    project=out/"platform-two.gstudio"
    p.save(project)
    reopened=Project.load(project)
    assert len(reopened.timing()["notes"]) == 7
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/"take.wav"
        data=render(p,wav)
        assert data==render(reopened,wav)
    a,b=part(data,0,LENGTH),part(data,2,2+LENGTH)
    verify(a,b)
    for name,source in (("sound-a",a),("sound-b",b)):
        target=out/(name+".mp3")
        subprocess.run(["ffmpeg","-v","error","-y","-f","s16le","-ar",str(RATE),
                        "-ac","2","-i","-","-map_metadata","-1","-c:a","libmp3lame",
                        "-b:a","32k",str(target)],input=source,check=True)
        decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(target),"-f","s16le","-"])
        assert len(decoded)==len(source)
        measure = peak(part(decoded,.69,.80))
        assert (measure > 80) if name == "sound-a" else (measure < 15)
    print(f"Two {LENGTH:.2f}s clips; first two contacts match exactly, only A rings. Reopened project matches PCM.")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    build(parser.parse_args().out)
