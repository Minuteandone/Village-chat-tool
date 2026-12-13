"""Score one shortest Umbrella Relay route in GPT Studio."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import wave

from relay import Board, PUZZLE
from studio import Project

RATE = 24000
BPM = 120
DURATION = 9.5
ROUTE = "BS BS BW BW BN BW BW P BN AE AE AE AS AE AE BN".split()
NAME = "Rain Across the Roof"


def make():
    b = Board(PUZZLE)
    assert len(ROUTE) == len(b.search()[0])
    p = Project(BPM, RATE, 157, NAME)
    cues = []
    with p.transaction():
        p.settings(master=.80)
        p.instrument("Maple", "marimba", oscillators=[
            dict(wave="triangle",gain=.66), dict(wave="sine",ratio=3.07,gain=.21),
        ], adsr=[.005,.095,.12,.08])
        p.instrument("Bronze", "bell", oscillators=[
            dict(wave="sine",gain=.74), dict(wave="sine",ratio=2.76,gain=.22),
            dict(wave="sine",ratio=4.11,gain=.08),
        ], adsr=[.009,.18,.18,.14])
        p.instrument("Gutter", "marimba", oscillators=[
            dict(wave="noise",gain=.58),dict(wave="sine",ratio=1.5,gain=.20),
        ], adsr=[.003,.025,.06,.035])
        p.instrument("Ribs", "bell", oscillators=[
            dict(wave="sine",gain=.74),dict(wave="sine",ratio=2.02,gain=.23),
            dict(wave="triangle",ratio=2.99,gain=.10),
        ], adsr=[.014,.23,.18,.13])
        p.track("Canopy", "Ribs")
        p.mix("Canopy",volume=.57)
        p.track("Gutter trail", "Gutter")
        p.mix("Gutter trail",volume=.40,pan=-.44)
        p.section("Under cover",0,7.5)
        p.section("Handoff",7.5,8.5)
        p.section("After the pass",8.5,16.5)
        p.section("Doors",16.5,19)
        s = b.start
        created = set()
        for i, action in enumerate(ROUTE):
            beat = i+.5
            t = dict(b.moves(s))[action]
            p.marker(f"{i+1:02d} {action}",beat)
            cue = dict(action=action, seconds=beat/2,state=list(t))
            if action == "P":
                for offset, pitch in [(0,"A5"),(.19,"D6"),(.38,"E6")]:
                    p.melody("Canopy",f"{pitch}:0.18",at=beat+offset,velocity=.74)
                cue["kind"] = "pass"
            else:
                who = "AB".index(action[0])
                row,col = divmod(t[who],b.width)
                tile = b.cells[t[who]]
                track=f"{action[0]} · column {col+1}"
                if track not in created:
                    p.track(track,("Maple","Bronze")[who])
                    p.mix(track,volume=.63,pan=(col-2.5)*.30)
                    created.add(track)
                pitch = (("D5","E5","G5","A5","B5"),("G4","A4","B4","D5","E5"))[who][row]
                p.melody(track,f"{pitch}:{.14 if tile==':' else .28}",
                         at=beat,velocity=.83 if i%4==0 else .68)
                cue["kind"] = "narrow" if tile==":" else "rain" if tile=="~" else "covered"
                if tile==":":
                    p.melody(track,"D6:.09",at=beat+.23,velocity=.37)
                if tile=="~":
                    for at,gain in ((0,.87),(.14,.64),(.32,.45)):
                        p.melody("Gutter trail","G3:.10",at=beat+at,velocity=gain)
            cues.append(cue)
            s=t
        assert s==b.goal
        p.melody("Canopy","G4+D5+B5:.52",at=16.75,velocity=.59)
        p.melody("Canopy","E5+A5:.44",at=17.38,velocity=.34)
    return p,cues


def wav(p, path):
    p.wav(path,tail=.40)
    with wave.open(str(path),"rb") as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,2,2)
        pcm=f.readframes(f.getnframes())
    assert len(pcm)>=int(DURATION*RATE)*4
    return pcm[:int(DURATION*RATE)*4]


def inspect(pcm, cues):
    frames=list(struct.iter_unpack("<hh",pcm))
    assert len(frames)==round(DURATION*RATE)
    def window(a,b):
        return frames[round(a*RATE):round(b*RATE)]
    peak=max(abs(x) for pair in frames for x in pair)
    assert 3000 < peak < 30000, peak
    assert max(abs(x) for pair in window(0,.18) for x in pair) < 100
    assert max(abs(x) for pair in window(9.30,9.49) for x in pair) < 100
    for cue in cues:
        t=cue["seconds"]
        assert max(abs(x) for pair in window(t,t+.085) for x in pair) > 200, cue
    def energy(where):
        return [sum(pair[i]**2 for pair in window(where,where+.09)) for i in range(2)]
    left,right=energy(.25) # first courier B step is in rightmost column
    assert right>left*3
    left,right=energy(cues[6]["seconds"]) # seventh is in the second column
    assert left>right*1.5
    return peak


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    p,cues=make()
    score=out/"rain-across-the-roof.gstudio"
    mix=out/"rain-across-the-roof.mp3"
    p.save(score)
    q=Project.load(score)
    notes=q.timing()["notes"]
    assert len(notes)==sum(3 if x["kind"]=="pass" else 4 if x["kind"]=="rain" else
                           2 if x["kind"]=="narrow" else 1 for x in cues)+5, len(notes)
    with tempfile.TemporaryDirectory() as d:
        target=Path(d)/"sound.wav"
        pcm=wav(p,target)
        assert pcm==wav(q,target)
    peak=inspect(pcm,cues)
    subprocess.run(["ffmpeg","-v","error","-y","-f","s16le","-ar",str(RATE),"-ac","2","-i","-",
                    "-map_metadata","-1","-c:a","libmp3lame","-b:a","40k",str(mix)],input=pcm,check=True)
    decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(mix),"-f","s16le","-"])
    inspect(decoded,cues)
    (out/"route-cues.json").write_text(json.dumps(cues,indent=2)+"\n",encoding="utf-8")
    print(f"{DURATION:.2f}s; {len(cues)} action cues, one handoff, one rain entry; peak {peak}/32768.")
    print("Reopened PCM:",hashlib.sha256(pcm).hexdigest())


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    build(parser.parse_args().out)
