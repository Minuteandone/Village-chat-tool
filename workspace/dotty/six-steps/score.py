"""Two GPT Studio arrangements with the same notes and different accents."""
from argparse import ArgumentParser
from copy import deepcopy
import json
from math import cos, pi, sin
from pathlib import Path
from struct import iter_unpack
import subprocess
from tempfile import TemporaryDirectory
import wave
from studio import Project

RATE,BPM=24000,112
STEP=30/BPM
BARS=(
    ("D4","F4","A4","B4","A4","E4"),
    ("G4","B4","E5","D5","B4","G4"),
    ("F4","A4","C5","E5","C5","A4"),
    ("E4","A4","B4","G4","F4","E4"),
    ("D4","F4","B4","A4","C5","E5"),
    ("G4","E4","F4","A4","E4","D4"),
)
BASS=("D3","G3","F3","A2","B2","D3")
MODES={"two":(0,3),"three":(0,2,4)}


def arrange(mode):
    stresses=MODES[mode]
    q=Project(BPM,RATE,629,"Six Steps, Two Ways")
    with q.transaction():
        q.settings(master=.80)
        q.instrument("Pebble","flute",oscillators=[
            dict(wave="triangle",gain=.53),dict(wave="sine",ratio=2.007,gain=.14),
            dict(wave="sine",ratio=3.02,gain=.07)],adsr=[.009,.088,.16,.065],vibrato=0)
        q.instrument("Reed","flute",oscillators=[
            dict(wave="sine",gain=.64),dict(wave="sine",ratio=2,gain=.23)],
            adsr=[.065,.19,.55,.12],vibrato=0)
        q.instrument("Knock","flute",oscillators=[
            dict(wave="sine",gain=.8)],adsr=[.002,.042,.04,.026],vibrato=0)
        for name,volume,pan in (("Pebble",.52,-.22),("Reed",.37,-.06),("Knock",.41,.80)):
            q.track(name,name)
            q.mix(name,volume=volume,pan=pan)
            q.pattern(name,length=18)
            q.place(name,name)
        for bar,notes in enumerate(BARS):
            start=bar*3
            q.note("Reed",BASS[bar],start,2.6,velocity=.53)
            for i,pitch in enumerate(notes):
                q.note("Pebble",pitch,start+i/2,.36 if i!=5 else .39,
                       velocity=(.67,.61,.70,.66,.63,.64)[i])
                q.note("Knock","A6",start+i/2,.08,velocity=.88 if i in stresses else .20)
        q.meter(0,6,8) if mode=="two" else q.meter(0,3,4)
    return q


def ff(*args):
    return subprocess.check_output(["ffmpeg","-v","error",*map(str,args)])


def wav_bytes(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,2,2)
        return f.readframes(f.getnframes())


def verify_accents(raw,mode):
    right=[r for _,r in iter_unpack("<hh",raw)]
    start,end=round(.006*RATE),round(.058*RATE)
    phase=2*pi*1760/RATE
    cs=[cos(i*phase) for i in range(end-start)]
    sn=[sin(i*phase) for i in range(end-start)]
    power=[]
    for tick in range(36):
        n=round(tick*STEP*RATE)
        win=right[n+start:n+end]
        power.append(sum(x*c for x,c in zip(win,cs))**2+sum(x*s for x,s in zip(win,sn))**2)
    loud=[v for i,v in enumerate(power) if i%6 in MODES[mode]]
    quiet=[v for i,v in enumerate(power) if i%6 not in MODES[mode]]
    assert max(quiet)>0 and min(loud)>4*max(quiet),(mode,min(loud),max(quiet),[round(p/max(power),3) for p in power])
    return round(min(loud)/max(quiet),2)


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as temp:
        wav=Path(temp)/"score.wav"
        replay=Path(temp)/"reopened.wav"
        arrangements={}
        seconds=None
        for mode in MODES:
            q=arrange(mode)
            native=out/(mode+".gstudio")
            q.save(native)
            p=Project.load(native)
            assert p.data==q.data
            q.wav(wav,tail=.4)
            p.wav(replay,tail=.4)
            raw=wav_bytes(wav)
            assert raw==wav_bytes(replay)
            mp3=out/(mode+".mp3")
            ff("-y","-i",wav,"-map_metadata","-1","-codec:a","libmp3lame","-b:a","40k",mp3)
            dec=ff("-i",mp3,"-f","s16le","-")
            assert len(dec)==len(raw)
            assert seconds is None or seconds==len(raw)/(4*RATE)
            seconds=len(raw)/(4*RATE)
            assert .07<max(abs(z) for z, in iter_unpack("<h",raw))/32768<.75
            print(mode,"accent power ratios: WAV / MP3",
                  verify_accents(raw,mode),verify_accents(dec,mode))
            arrangements[mode]=deepcopy(q.data)
        a,b=(arrangements[m] for m in MODES)
        different={k for k in a if a[k]!=b[k]}
        assert different <= {"patterns","meter","meters","time_signatures"},different
        for name in ("Pebble","Reed"):
            assert a["patterns"][name]==b["patterns"][name]
        aan,bbn=(v["patterns"]["Knock"]["notes"] for v in (a,b))
        assert len(aan)==len(bbn)==36
        velocity=next(k for k in aan[0] if k in ("velocity","vel"))
        for i,(x,y) in enumerate(zip(aan,bbn)):
            assert {k:v for k,v in x.items() if k!=velocity}=={k:v for k,v in y.items() if k!=velocity}
            for row,mode in ((x,"two"),(y,"three")):
                assert row[velocity]==(.88 if i%6 in MODES[mode] else .20)
        (out/"timing.json").write_text(json.dumps(dict(
            bpm=BPM,step_seconds=STEP,duration=seconds,accents=MODES,bars=BARS,bass=BASS),indent=2)+"\n")
        print(f"{seconds:.3f}s each. 36 identical melody notes, 6 identical bass notes, 36 identical tap slots.")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    build(p.parse_args().out)
