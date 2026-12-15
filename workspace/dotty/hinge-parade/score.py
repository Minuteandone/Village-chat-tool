"""Compose and verify an editable hocket for wood, glass, and heel taps."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import wave
from struct import iter_unpack
from studio import Project

RATE = 24000
BPM = 100
TICK = .3
CUE = 7.2
# Eighth-note offsets across two 5/8 + 7/8 pairs. Rest is an active choice.
LINE = [(0,"D4"),(1,"A4"),(3,"F4"),(4,"E4"),(5,"G4"),(7,"C5"),
        (8,"Bb4"),(10,"A4"),(12,"D4"),(14,"F4"),(15,"G4"),
        (16,"C5"),(17,"Bb4"),(19,"E4"),(20,"F4"),(22,"D4")]
TAPS = [0,2,5,8,10,12,14,17,20,22]
VOICES = ("Wood", "Glass")


def arrangement():
    return [{"tick":start+tick,"pitch":pitch,"voice":VOICES[(i+j)%2]}
            for j,start in enumerate((0,24)) for i,(tick,pitch) in enumerate(LINE)]


def score():
    p = Project(BPM,RATE,1953,"The Hinge Parade")
    events = arrangement()
    with p.transaction():
        p.settings(master=.82)
        p.instrument("Wood","flute",oscillators=[
            dict(wave="triangle",gain=.56),
            dict(wave="sine",ratio=2.02,gain=.13),
            dict(wave="sine",ratio=3.01,gain=.06)],
            adsr=[.012,.095,.21,.065],vibrato=0)
        p.instrument("Glass","flute",oscillators=[
            dict(wave="sine",gain=.49),
            dict(wave="sine",ratio=2.7,gain=.22),
            dict(wave="sine",ratio=4.07,gain=.09)],
            adsr=[.007,.13,.16,.08],vibrato=0)
        p.instrument("Heel","flute",oscillators=[
            dict(wave="sine",gain=.58),
            dict(wave="triangle",ratio=1.51,gain=.15)],
            adsr=[.003,.049,.02,.035],vibrato=0)
        for track,volume,pan in (("Wood",.75,-.48),("Glass",.75,.48),("Heel",.34,0)):
            p.track(track,track)
            p.mix(track,volume=volume,pan=pan)
            p.pattern(track,length=24)
            p.place(track,track)
        for e in events:
            offset=e["tick"]%24
            p.note(e["voice"],e["pitch"],e["tick"]/2,.37 if offset in (4,16,22) else .33,
                   velocity=.8 if offset in (0,5,12,17,22) else .68)
        for start in (0,24):
            for tick in TAPS:
                p.note("Heel","D2" if tick in (0,5,12,17) else "A2",(tick+start)/2,.18,
                       velocity=.64 if tick in (0,5,12,17) else .44)
        for tick in range(0,48,12):
            p.meter(tick/2,5,8)
            p.meter((tick+5)/2,7,8)
        p.marker("First pass",0)
        p.marker("Wood and glass swap",12)
    return p


def pcm(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,2,2)
        return f.readframes(f.getnframes())


def ff(*args):
    return subprocess.check_output(["ffmpeg","-v","error",*map(str,args)])


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    p=score()
    notes=arrangement()
    assert len(notes)==32
    for a,b in zip(notes[:16],notes[16:]):
        assert b["tick"]-a["tick"]==24 and b["pitch"]==a["pitch"] and b["voice"]!=a["voice"]
    out.joinpath("timing.json").write_text(json.dumps(
        dict(bpm=BPM,tick_seconds=TICK,cue_seconds=CUE,notes=notes,taps=TAPS),indent=2)+"\n")
    native=out/"hinge-parade.gstudio"
    p.save(native)
    with TemporaryDirectory() as path:
        wav=Path(path)/"mix.wav"
        copy=Path(path)/"copy.wav"
        p.wav(wav,tail=.45)
        q=Project.load(native)
        assert q.data==p.data
        q.wav(copy,tail=.45)
        raw=pcm(wav)
        assert raw==pcm(copy)
        mp3=out/"hinge-parade.mp3"
        ff("-y","-i",wav,"-map_metadata","-1","-codec:a","libmp3lame","-b:a","40k",mp3)
        decoded=ff("-i",mp3,"-f","s16le","-")
        assert len(decoded)==len(raw)
        # Early stereo energy at each melody onset should follow the assigned performer.
        # Heel taps are centered; check both exported forms, not just the pan settings.
        for source in (raw,decoded):
            samples=list(iter_unpack("<hh",source))
            for e in notes:
                t=e["tick"]*TICK
                window=samples[round((t+.025)*RATE):round((t+.115)*RATE)]
                l=sum(x*x for x,y in window)
                r=sum(y*y for x,y in window)
                assert min(l,r)>0
                assert (l>1.18*r if e["voice"]=="Wood" else r>1.18*l),(e,l,r)
            peak=max(abs(v) for pair in samples for v in pair)/32768
            assert .08<peak<.85,peak
        print(f"{len(raw)/(4*RATE):.2f}s; 32 onset pan checks per format; reopened WAV identical.")


if __name__=="__main__":
    pa=argparse.ArgumentParser(description=__doc__)
    pa.add_argument("out",type=Path)
    build(pa.parse_args().out)
