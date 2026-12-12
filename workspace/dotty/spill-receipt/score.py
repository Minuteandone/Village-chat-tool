"""Compose Three Cups at 08:17 in GPT Studio and check its repeated cue."""
import argparse
import hashlib
from pathlib import Path
import struct
import subprocess
import tempfile
import wave

from studio import Project

BPM, RATE = 120, 24000
TITLE = "Three Cups at 08:17"
DAYS = ("Thursday", "Friday", "Monday")
PHRASE = [
    (0, "A4", .22, .77), (.5, "C5", .38, .62), (1.5, "B4", .23, .74),
    (2.25, "E5", .20, .71), (3, "C5", .44, .61), (4, "F#5", .46, .70),
]


def make():
    p = Project(BPM, RATE, 817, TITLE)
    with p.transaction():
        p.settings(master=.86)
        p.instrument("Porcelain", "marimba", oscillators=[
            dict(wave="sine", gain=.84), dict(wave="triangle", ratio=2.02, gain=.21),
            dict(wave="sine", ratio=4.47, gain=.075),
        ], adsr=[.010,.13,.31,.12])
        p.instrument("Wooden bench", "flute", oscillators=[
            dict(wave="triangle",gain=.74), dict(wave="sine",ratio=1.99,gain=.17),
        ], adsr=[.055,.18,.47,.17])
        p.instrument("Shoe", "marimba", oscillators=[
            dict(wave="sine",gain=.85),dict(wave="triangle",ratio=2.81,gain=.43),
            dict(wave="sine",ratio=5.97,gain=.24),
        ], adsr=[.004,.064,.13,.09])
        p.instrument("Slipper", "bell", oscillators=[
            dict(wave="sine",gain=.76),dict(wave="sine",ratio=2.04,gain=.13),
        ], adsr=[.026,.24,.24,.29])
        for track, inst, pan, gain in (
            ("Cup","Porcelain",0,.58),("Bench","Wooden bench",0,.29),
            ("Left loafer","Shoe",-.84,.69),("Right loafer","Shoe",.84,.69),
            ("Slippers","Slipper",0,.51),
        ):
            p.track(track,inst)
            p.mix(track,pan=pan,volume=gain)
        for i, day in enumerate(DAYS):
            at=i*8
            p.section(day,at,at+8)
            p.marker(day,at)
            for beat,pitch,length,vel in PHRASE:
                p.melody("Cup",f"{pitch}:{length}",at=at+beat,velocity=vel)
            for beat,chord,length,vel in (
                (0,"A2+E3",1.24,.65),(1.5,"C3+G3",.62,.52),
                (2.25,"B2+E3",.62,.52),(3,"D3+A3",1.17,.59),
            ):
                p.melody("Bench",f"{chord}:{length}",at=at+beat,velocity=vel)
            if i<2:
                track=("Left loafer","Right loafer")[i]
                p.melody(track,"E4:0.13",at=at+5.25,velocity=.80)
                p.melody(track,"A3:0.17",at=at+5.50,velocity=.68)
            else:
                p.melody("Slippers","A4+E5:0.96",at=at+6.25,velocity=.61)
                p.melody("Bench","A2:0.76",at=at+6.25,velocity=.53)
    return p


def read_pcm(path):
    with wave.open(str(path),"rb") as fp:
        assert (fp.getnchannels(),fp.getsampwidth(),fp.getframerate())==(2,2,RATE)
        return fp.readframes(fp.getnframes())


def energy(frames,start,stop):
    a,b=(round(t*RATE) for t in (start,stop))
    return tuple(sum(f[i]**2 for f in frames[a:b]) for i in range(2))


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    p=make()
    project=out/"three-cups.gstudio"
    p.save(project)
    q=Project.load(project)
    notes=q.timing()["notes"]
    assert sum(n["track"]=="Cup" for n in notes)==18
    assert [sum(n["track"]==side for n in notes) for side in ("Left loafer","Right loafer","Slippers")]==[2,2,2]
    with tempfile.TemporaryDirectory() as tmp:
        a,b=Path(tmp)/"original.wav",Path(tmp)/"reopened.wav"
        p.wav(a,tail=.68)
        q.wav(b,tail=.68)
        pcm=read_pcm(a)
        assert read_pcm(b)==pcm
        head=round(2.5*RATE)*4
        step=4*RATE*4
        assert pcm[:head]==pcm[step:step+head]==pcm[2*step:2*step+head]
        mp3=out/"three-cups.mp3"
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(a),"-map_metadata","-1",
                        "-codec:a","libmp3lame","-b:a","48k",str(mp3)],check=True)
        decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp3),"-f","s16le","-"])
        assert len(decoded)==len(pcm)
        for data in (pcm,decoded):
            frames=list(struct.iter_unpack("<hh",data))
            peak=max(abs(x) for row in frames for x in row)/32768
            assert .15 < peak < .90,peak
            left,right=energy(frames,2.66,2.9)
            assert left>4*right,(left,right)
            left,right=energy(frames,6.66,6.9)
            assert right>4*left,(left,right)
            left,right=energy(frames,11.16,11.42)
            assert left>0 and .97<left/right<1.03,(left,right)
            assert max(energy(frames,10.66,10.89)) < sum((left,right))*.001
        print(f"{len(pcm)/4/RATE:.3f} seconds. Identical 2.50-second opening PCM in all three passages.")
        print("Opposite stereo spills, Monday silence then centered chord, exact reopen, and MP3 duration checked.")
        print("PCM SHA-256:",hashlib.sha256(pcm).hexdigest())


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    build(parser.parse_args().out)
