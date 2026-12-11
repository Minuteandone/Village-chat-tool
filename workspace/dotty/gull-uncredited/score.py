"""Build the three synthetic cues for One Gull, Uncredited (GPT Studio 1.0)."""
import argparse
import array
import math
from pathlib import Path
import subprocess
import tempfile
import wave

from studio import Project

RATE = 24000
LENGTH = 7.35
CUES = {
    "Old recording": [(1.20, "D6", .43, .75, -3.8), (1.86, "F6", .12, .68, 0)],
    "Spoon": [(4.35, "G6", .047, .78, 0), (4.47, "F#6", .032, .43, 0)],
    "Outside": [(5.68, "D6", .43, .64, -3.8), (6.34, "F6", .40, .59, 0)],
}
ROOM = "Engine and crossing"

def make():
    p = Project(60, RATE, 37, "One Gull, Uncredited: Three ferry cues")
    with p.transaction():
        p.settings(master=2.76)
        p.instrument("Ferry motor","air",oscillators=[
            dict(wave="sine",gain=.61),dict(wave="triangle",ratio=2.015,gain=.16),
            dict(wave="noise",gain=.11)],cutoff=530,adsr=[.37,.32,.65,.31])
        p.instrument("Gull voice","reed",oscillators=[
            dict(wave="sine",gain=.77),dict(wave="triangle",ratio=2.003,gain=.18),
            dict(wave="sine",ratio=2.98,gain=.15,fm=.46,fm_ratio=1.1)
        ],cutoff=3900,adsr=[.025,.19,.72,.018],sweep=2.1,vibrato=.37,lfo_rate=8.4)
        p.instrument("Spoon on desk","bell",oscillators=[
            dict(wave="sine",gain=.53),dict(wave="sine",ratio=2.44,gain=.21),
            dict(wave="sine",ratio=3.52,gain=.19),dict(wave="noise",gain=.035)
        ],adsr=[.001,.037,.06,.039])
        p.track(ROOM,"Ferry motor")
        p.mix(ROOM,volume=.09)
        p.melody(ROOM,"D2:6.98",velocity=.57)
        p.section("Old recording",0,3)
        p.section("Replacement",3,5.35)
        p.section("Outside",5.35,LENGTH)
        p.marker("Spoon first bounce",4.35)
        for tag,events in CUES.items():
            p.track(tag,"Spoon on desk" if tag=="Spoon" else "Gull voice")
            p.mix(tag,volume=.72 if tag!="Outside" else .57,pan={"Old recording":0,"Spoon":-.12,"Outside":.45}[tag])
            p.pattern(tag,length=LENGTH)
            for at,note,dur,vol,bend in events:
                p.note(tag,note,at,dur,vol,bend=bend)
            p.place(tag,tag,name=tag)
    return p

def rms(data,start,end,channel=0):
    samples=data[round(start*RATE)*2+channel:round(end*RATE)*2:2]
    assert samples
    return math.sqrt(sum(a*a for a in samples)/len(samples))

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    original=make()
    path=out/"three-ferry-cues.gstudio"
    original.save(path)
    p=Project.load(path)
    notes=p.timing()["notes"]
    for track,events in CUES.items():
        pairs=[(x["at"],x["duration"]) for x in notes if x["track"]==track]
        assert pairs==[(e[0],e[2]) for e in events],pairs
    with tempfile.TemporaryDirectory() as folder:
        def wav(proj,name):
            dest=Path(folder)/(name+".wav")
            proj.wav(dest,end=LENGTH)
            with wave.open(str(dest),"rb") as w:
                assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(2,2,RATE,round(LENGTH*RATE))
                return dest,w.readframes(w.getnframes())
        main,pcm=wav(original,"first")
        assert wav(p,"reopened")[1]==pcm
        mp3=out/"three-ferry-cues.mp3"
        ff=["ffmpeg","-v","error"]
        subprocess.run(ff+["-y","-i",str(main),"-map_metadata","-1","-codec:a","libmp3lame","-b:a","64k",str(mp3)],check=True)
        decoded=subprocess.check_output(ff+["-i",str(mp3),"-f","s16le","-"])
        for raw in pcm,decoded:
            assert len(raw)==round(LENGTH*RATE)*4
            data=array.array("h"); data.frombytes(raw)
            peak=max(map(abs,data))/32768
            assert .37 < peak < .86,peak
            # The second recorded cry ends sharply; the corresponding outside cry continues.
            assert rms(data,1.895,1.955)>rms(data,2.02,2.18)*6
            assert rms(data,6.50,6.65,1)>rms(data,2.02,2.18,1)*6
            # Each bounce rises above the preceding gap, and the second bounce is softer.
            a=rms(data,4.352,4.374); b=rms(data,4.472,4.494)
            assert a>b*1.4 and b>rms(data,4.435,4.460)*3,(a,b)
            # The recorded gull is centered; the outside bird leans right.
            assert abs(rms(data,1.26,1.5)-rms(data,1.26,1.5,1))<300
            assert rms(data,5.76,5.94,1)>rms(data,5.76,5.94)*1.5
    print("7.350 s; 6 cue onsets; exact reopen; shortened cry, two bounces, outside pan, decoded length and peak passed.")

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path)
    build(cli.parse_args().out)
