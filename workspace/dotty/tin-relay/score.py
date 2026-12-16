"""One synthetic tin strike, four clip-edit voices, no MIDI instruments."""
from argparse import ArgumentParser
from array import array
from base64 import b64decode
from math import exp, pi, sin
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave
from studio import Project

RATE=24000
BPM=120
DURATION=.4
SOURCE="Knuckle on tin"


def strike(path):
    rng=Random(318)
    buf=array("h")
    previous=0.
    for i in range(round(DURATION*RATE)):
        t=i/RATE
        n=rng.uniform(-1,1)
        click=(n-previous)*.24*exp(-t/.009)
        previous=n
        modes=sum(a*sin(2*pi*f*t)*exp(-t/tau) for f,a,tau in (
            (293.6648,.44,.10),(587.3295,.22,.076),
            (921.7,.13,.051),(1718.3,.07,.027),(2903,.035,.016)))
        gate=min(1,i/7,(round(DURATION*RATE)-1-i)/240)
        buf.append(round(30000*gate*(click+modes)))
    if sys.byteorder!="little":
        buf.byteswap()
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,RATE,0,"NONE","not compressed"))
        w.writeframes(buf.tobytes())


def arrange(source):
    p=Project(BPM,RATE,317,"Tin Relay")
    with p.transaction():
        p.settings(master=.85)
        p.import_audio(SOURCE,source)
        for name,v,pan in (("Rim",.30,-.53),("Knock",.50,.02),("Ring",.58,.41),("Draw",.43,-.19)):
            p.track(name,kind="audio")
            p.mix(name,volume=v,pan=pan)
        for name,start,end in (("Pass it once",0,8),("Over the table",8,24),("Put it down",24,32)):
            p.section(name,start,end)
            p.marker(name,start)

        def tap(track,beat,end,pitch=0,reverse=False,stretch=1):
            p.audio_clip(track,SOURCE,at=beat,end=end,semitones=pitch,reverse=reverse,
                         stretch=stretch,fade_in=.003,fade_out=.018 if end>.1 else .008)

        # The extra tick in bar four is picked up a beat early by the low knock.
        for bar,beats in enumerate([
            [0,1.5,2.75],[.5,1.5,3],[0,1,2.5,3.5],[.5,1.5,2.75,3.25],
            [0,1.5,2.75],[.5,1.5,3],[0,1,2.5,3.5],[.5,1.5,2.75],
        ]):
            for j,b in enumerate(beats):
                tap("Rim",4*bar+b,.058,12+(j%2)*5)
        for b in (4,7,8,10.75,12,14.25,15,16,19,20,22.75,24,26.75,28,30.5):
            tap("Knock",b,.30,-19)
        # The tin's fundamental is D4. The middle phrase brightens through B.
        phrases=[
            [(1,0),(2,7),(3.25,5)],[(.5,3),(2,2),(3,0)],
            [(0,0),(1.75,10),(2.5,9),(3.25,7)],[(.5,5),(1.25,3),(3,2)],
            [(0,0),(1,7),(2.5,12),(3.25,9)],[(.5,10),(2,7),(3,5)],
            [(0,3),(1.5,2),(3,-2)],[(0,0),(2,7),(3,0)],
        ]
        for bar,phrase in enumerate(phrases):
            for b,pitch in phrase:
                tap("Ring",4*bar+b,.33,pitch)
        # At 120 BPM a .4 s reverse with 1.25x stretch takes precisely one beat.
        for b,pitch in [(7,0),(11,7),(15,3),(19,0),(23,3),(27,0),(30,0)]:
            tap("Draw",b,.4,pitch,True,1.25)
    return p


def read(path):
    with wave.open(str(path),"rb") as w:
        assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(2,RATE,2)
        a=array("h",w.readframes(w.getnframes()))
    if sys.byteorder!="little":
        a.byteswap()
    return a


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    src=out/"tin.wav"
    strike(src)
    score=arrange(src)
    native=out/"tin-relay.gstudio"
    score.save(native)
    q=Project.load(native)
    assert set(q.data["assets"])=={SOURCE}
    assert b64decode(q.data["assets"][SOURCE]["wav"])==src.read_bytes()
    tracks=q.data["tracks"]
    clips=[c for t in tracks.values() for c in t["clips"].values()]
    assert len(tracks)==4 and len(clips)==75 and all(c["source"]==SOURCE for c in clips)
    assert all(c["edits"]["reverse"] and c["stretch"]==1.25 for c in tracks["Draw"]["clips"].values())
    assert q.events()==[] and q.end()==32
    with TemporaryDirectory() as temp:
        work=Path(temp)
        a,b=(work/f"{c}.wav" for c in "ab")
        score.wav(a,tail=0)
        q.wav(b,tail=0)
        assert a.read_bytes()==b.read_bytes()
        full=read(b)
        assert len(full)==2*RATE*16
        peak=max(map(abs,full))
        assert 4500<peak<30000 and full[::2]!=full[1::2]
        for t in tracks:
            target=work/"solo.wav"
            q.wav(target,tracks=[t],tail=0)
            stem=read(target)
            assert len(stem)==len(full) and max(map(abs,stem))>1000, t
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(b),"-map_metadata","-1",
                        "-codec:a","libmp3lame","-b:a","96k",str(out/"tin-relay.mp3")],check=True)
        print(f"One embedded WAV, {len(clips)} clips, four non-silent stems, 16 seconds, PCM peak {peak}. Reopened mix exact.")

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("out",type=Path)
    build(ap.parse_args().out)
