"""Relay at the Reeds: a dry 32-note hocket, rendered in GPT Studio."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import struct
import subprocess
import sys
import wave
from studio import Project

RATE, BPM = 16000, 100
TITLES = ("Wood", "Reed")
# A single tune in D Dorian. W/R labels show who receives each note.
PITCHES = (
    "D4 F4 A4 G4 E4 G4 B4 A4",
    "C5 A4 B4 G4 F4 E4 F4 A4",
    "D5 C5 A4 G4 F4 A4 B4 D5",
    "C5 A4 G4 E4 F4 E4 C4 D4",
)
OWNERS = ("WWRRWRWR", "RRWWRWRW", "WRRRWWRW", "RRWWRWRW")


def session(which):
    p = Project(BPM, RATE, 379, "Relay at the Reeds")
    with p.transaction():
        p.settings(master=.92)
        p.instrument("Wood","flute",oscillators=[
            {"wave":"sine","ratio":1,"gain":.79},{"wave":"sine","ratio":3,"gain":.11},
            {"wave":"sine","ratio":5,"gain":.025}],adsr=[.004,.095,.33,.04],vibrato=0)
        p.instrument("Reed","flute",oscillators=[
            {"wave":"sine","ratio":1,"gain":.64},{"wave":"sine","ratio":2,"gain":.23},
            {"wave":"sine","ratio":4,"gain":.04}],adsr=[.026,.08,.63,.035],vibrato=0)
        for title,pan,volume in zip(TITLES,(-.42,.42),(1.25,1.00)):
            p.track(title,title)
            p.mix(title,pan=pan,volume=volume)
        for i,(melody,owners) in enumerate(zip(PITCHES,OWNERS)):
            p.marker(f"Phrase {i+1}",4*i)
            for title in TITLES:
                pat=f"{title} {i+1}"
                p.pattern(pat,length=4)
                p.place(title,pat,4*i)
                for j,(note,owner) in enumerate(zip(melody.split(),owners)):
                    if owner==title[0] and which in (title.lower(),"relay"):
                        velocity=(.74,.64,.70,.63,.73,.64,.70,.67)[j]
                        p.note(pat,note,j/2,.42 if j==7 else .37,velocity=velocity)
    return p


def pcm(wav):
    with wave.open(str(wav),"rb") as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,2,2)
        return f.readframes(f.getnframes())


def record(out,tmp,which):
    p=session(which)
    path=out/(which+".gstudio")
    p.save(path)
    q=Project.load(path)
    assert p.data==q.data
    wav=tmp/(which+".wav")
    p.wav(wav,tail=.15)
    first=pcm(wav)
    q.wav(wav,tail=.15)
    assert first==pcm(wav)
    flac=out/(which+".flac")
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-map_metadata","-1",
                    "-compression_level","12",str(flac)],check=True)
    assert first==subprocess.check_output(["ffmpeg","-v","error","-i",str(flac),"-f","s16le","-"])
    return first


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    assert all(len(p.split())==len(o)==8 for p,o in zip(PITCHES,OWNERS))
    with TemporaryDirectory() as temp:
        clips={n:record(out,Path(temp),n) for n in ("wood","reed","relay")}
    every="".join(OWNERS)
    slot=round(RATE*30/BPM)
    frames=len(clips["relay"])//4
    assert frames==156000 and all(len(c)==frames*4 for c in clips.values())
    events=[]
    for i,(n,owner) in enumerate(zip(" ".join(PITCHES).split(),every)):
        region=slice(4*i*slot,4*(i+1)*slot)
        expected=clips["wood" if owner=="W" else "reed"][region]
        other=clips["reed" if owner=="W" else "wood"][region]
        mix=clips["relay"][region]
        assert mix==expected and any(expected) and not any(other),i+1
        voice="Wood" if owner=="W" else "Reed"
        active=[j for j,(l,r) in enumerate(struct.iter_unpack("<hh",mix)) if l or r]
        assert 0<=active[0]<100 and active[-1]<slot-20
        events.append({"slot":i+1,"at":round(i*slot/RATE,2),"pitch":n,"voice":voice,
                       "first_active_frame":i*slot+active[0],
                       "last_active_frame":i*slot+active[-1]})
    assert all(not any(c[len(every)*slot*4:]) for c in clips.values())
    summary={"bpm":BPM,"sample_rate":RATE,"frames":frames,"duration_seconds":frames/RATE,
            "slot_seconds":slot/RATE,"cue_seconds":[0,2.4,4.8,7.2],
            "one_voice_per_slot":len(events),"pcm_sha256":{k:hashlib.sha256(v).hexdigest()
            for k,v in clips.items()},"events":events}
    (out/"measurement.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(f"{len(events)} occupied slots; opposite solo silent and mix sample-exact in every slot.")
    print(f"{every.count('W')} Wood, {every.count('R')} Reed; {frames/RATE:.2f} seconds.")


if __name__=="__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
