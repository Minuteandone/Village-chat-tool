"""Make a small two-part canon in GPT Studio."""
from pathlib import Path
import argparse
import struct
import subprocess
import tempfile
import wave

from studio import Project

MELODY = (
    (0, "D5", .40, .76), (.75, "F5", .27, .59), (1.5, "A4", .55, .72),
    (2.75, "D5", .55, .80),
    (4, "A4", .35, .77), (4.75, "C5", .30, .63), (5.5, "D5", .48, .73),
    (6.75, "F5", .55, .74),
    (8, "F4", .40, .70), (8.75, "A4", .38, .80), (9.5, "C5", .42, .70),
    (10.75, "A4", .62, .59), (12, "D5", .85, .67),
)
DELAY, BPM, RATE = 4, 100, 24000
LANES=("First footsteps", "Ghost footsteps")

def make():
    p=Project(BPM,RATE,19,"Last Shift Canon")
    with p.transaction():
        p.settings(master=.94)
        p.instrument("Pearwood","marimba",oscillators=[
            {"wave":"sine","gain":.81}, {"wave":"sine","ratio":2,"gain":.22},
            {"wave":"sine","ratio":3.003,"gain":.08}],adsr=[.008,.17,.15,.13])
        for i,name in enumerate(LANES):
            p.track(name,"Pearwood")
            p.mix(name,pan=(-.75,.75)[i],volume=(1.25,1.02)[i])
            for offset,pitch,dur,velocity in MELODY:
                p.melody(name,f"{pitch}:{dur}",at=offset+i*DELAY,velocity=velocity,
                         name=f"{name} · {offset:g}")
        p.instrument("Low stair","flute",oscillators=[{"wave":"sine","gain":.9}],adsr=[.023,.19,.24,.20])
        p.track("Stairwell","Low stair")
        p.mix("Stairwell",volume=.40)
        for at,pitch in ((0,"D3"),(2,"A2"),(4,"F3"),(6,"C3"),(8,"A2"),(10,"F3"),(12,"D3"),(16,"D3")):
            p.melody("Stairwell",pitch+":1.25",at=at,velocity=.61,name=f"Stair {at}")
        for title,a,b in (("Record",0,4),("Ghost enters",4,8),("Both on the stairs",8,12),("Final delivery",12,18)):
            p.section(title,a,b)
        p.marker("Exact ghost entry",DELAY)
    return p

def pod(path):
    with wave.open(str(path),"rb") as r:
        assert (r.getsampwidth(),r.getnchannels(),r.getframerate()) == (2,2,RATE)
        return r.readframes(r.getnframes())

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    p=make()
    project, compressed = (out/name for name in ("last-shift-canon.gstudio","last-shift-canon.mp3"))
    p.save(project)
    opened=Project.load(project)
    timing=opened.timing()["notes"]
    part=lambda name,shift:[(n["at"]-shift,n["pitch"],n["duration"]) for n in timing if n["track"]==name]
    assert part(LANES[0],0)==part(LANES[1],DELAY)
    assert len(part(LANES[0],0))==len(MELODY)
    with tempfile.TemporaryDirectory() as temp:
        wav,reopened=(Path(temp)/name for name in ("source.wav","reopened.wav"))
        p.wav(wav,tail=.4)
        opened.wav(reopened,tail=.4)
        pcm=pod(wav)
        assert pod(reopened)==pcm
        samples=list(struct.iter_unpack("<hh",pcm))
        peak=max(abs(v) for pair in samples for v in pair)/32768
        assert .30<peak<.96
        left=sum(x*x for x,y in samples[:RATE//3]); right=sum(y*y for x,y in samples[:RATE//3])
        assert left>1.4*right
        a=round(15.85*60/BPM*RATE); z=round(16.8*60/BPM*RATE)
        left=sum(x*x for x,y in samples[a:z]); right=sum(y*y for x,y in samples[a:z])
        assert right>1.25*left
        ffmpeg=["ffmpeg","-v","error"]
        subprocess.run(ffmpeg+["-y","-i",str(wav),"-map_metadata","-1","-codec:a","libmp3lame","-b:a","80k",str(compressed)],check=True)
        decoded=subprocess.check_output(ffmpeg+["-i",str(compressed),"-f","s16le","-"])
        assert len(decoded)==len(pcm), (len(decoded),len(pcm))
        decoded_pairs=list(struct.iter_unpack("<hh",decoded))
        assert max(abs(v) for pair in decoded_pairs for v in pair)<32760
        print(f"{len(samples)/RATE:.3f} seconds, {len(MELODY)} paired notes, 4-beat echo, peak {peak:.3f}. Exact project reopen; stereo bias and decoded duration verified.")

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path,nargs="?",default=Path(__file__).resolve().parent)
    build(cli.parse_args().out)
