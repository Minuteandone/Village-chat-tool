"""Build Borrowed Window in GPT Studio 1.0."""
from pathlib import Path
import argparse
import struct
import subprocess
import tempfile
import wave

from studio import Project

BPM, RATE = 112, 24000
ROOMS = ("Amber window", "Blue window")
TUNE = (
    (0, "D5", .44, .78), (.75, "F5", .30, .59), (1.25, "A5", .70, .70),
    (2.25, "G5", .38, .68), (3, "E5", .60, .62),
    (4, "F5", .38, .72), (4.5, "A5", .34, .57), (5.25, "C6", .50, .74),
    (6, "Bb5", .38, .64), (6.5, "G5", .32, .59), (7, "D5", .78, .69),
)
LOWS = (
    ("D3", "Bb2", "G2", "A2"),
    ("D3", "F3", "Bb2", "C3"),
    ("G2", "A2", "Bb2", "D3"),
)
CHORDS = (
    ("F4+A4", "D4+F4", "Bb3+D4", "C4+E4"),
    ("F4+A4", "A3+C4", "F4+Bb4", "G3+C4"),
    ("Bb3+D4", "E4+G4", "D4+F4", "F4+A4"),
)

def make():
    p = Project(BPM, RATE, 23, "Borrowed Window")
    with p.transaction():
        p.settings(master=.88)
        p.instrument("Amber glass", "marimba", oscillators=[
            dict(wave="sine", gain=.90), dict(wave="sine", ratio=2, gain=.11),
            dict(wave="sine", ratio=3.995, gain=.14)], adsr=[.007,.155,.21,.11])
        p.instrument("Blue glass", "bell", oscillators=[
            dict(wave="sine", gain=.87), dict(wave="sine", ratio=2.009, gain=.18),
            dict(wave="sine", ratio=3.01, gain=.13)], adsr=[.010,.20,.17,.15])
        for i, track in enumerate(ROOMS):
            p.track(track, ("Amber glass", "Blue glass")[i])
            p.mix(track, pan=(-.84,.84)[i], volume=.94)
        p.instrument("Landing", "flute", oscillators=[
            dict(wave="sine", gain=.88), dict(wave="triangle", ratio=2.002, gain=.12)],
            adsr=[.035,.24,.45,.22])
        p.track("Landing", "Landing")
        p.mix("Landing", volume=.38)
        for phrase in range(3):
            start = 8 * phrase
            title = ("Left window", "Right window", "Pass it note by note")[phrase]
            p.section(title, start, start+8)
            p.marker(title, start)
            for i, (at, pitch, duration, velocity) in enumerate(TUNE):
                side = phrase if phrase < 2 else i % 2
                p.melody(ROOMS[side], f"{pitch}:{duration}", at=start+at,
                         velocity=velocity, name=f"{phrase+1}.{i+1}")
            for i, (low, chord) in enumerate(zip(LOWS[phrase], CHORDS[phrase])):
                at=start+i*2
                p.melody("Landing", low+":1.20", at=at, velocity=.48)
                p.melody("Landing", chord+":.69", at=at+.52, velocity=.29)
    return p

def read_wav(path):
    with wave.open(str(path), "rb") as w:
        assert (w.getsampwidth(),w.getnchannels(),w.getframerate()) == (2,2,RATE)
        return w.readframes(w.getnframes())

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    path=out/"borrowed-window.gstudio"
    original=make()
    original.save(path)
    p=Project.load(path)
    notes=[x for x in p.timing()["notes"] if x["track"] in ROOMS]
    assert len(notes)==33 and [sum(x["track"]==r for x in notes) for r in ROOMS]==[17,16]
    def phrase(i):
        return sorted((x["at"]-i*8,x["pitch"],x["duration"]) for x in notes if i*8<=x["at"]<(i+1)*8)
    assert phrase(0)==phrase(1)==phrase(2)
    assert [x["track"] for x in sorted(notes,key=lambda x:x["at"])]==(
        [ROOMS[0]]*11+[ROOMS[1]]*11+[ROOMS[i%2] for i in range(11)])
    mp3=out/"borrowed-window.mp3"
    with tempfile.TemporaryDirectory() as directory:
        a,b=(Path(directory)/f"{x}.wav" for x in ("original","reopened"))
        original.wav(a,tail=.42);p.wav(b,tail=.42)
        pcm=read_wav(a)
        assert pcm==read_wav(b)
        enc=["ffmpeg","-v","error"]
        subprocess.run(enc+["-y","-i",str(a),"-map_metadata","-1","-codec:a","libmp3lame","-b:a","64k",str(mp3)],check=True)
        decoded=subprocess.check_output(enc+["-i",str(mp3),"-f","s16le","-"])
        assert len(decoded)==len(pcm)
        for data in (pcm,decoded):
            frames=list(struct.iter_unpack("<hh",data))
            peak=max(abs(s) for f in frames for s in f)/32768
            assert .15<peak<.90,peak
            for i,note in enumerate(sorted(notes,key=lambda x:x["at"])):
                start=round((note["at"]*60/BPM+.020)*RATE)
                end=start+round(.095*RATE)
                e=[sum(f[k]**2 for f in frames[start:end]) for k in (0,1)]
                side=ROOMS.index(note["track"])
                assert e[side]>e[1-side]*1.9,(i,e)
        print(f"{len(pcm)/4/RATE:.3f} seconds, 33 melody attacks: left, right, then alternating. Exact reopen, decoded length, stereo accents and peak verified.")

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path)
    build(cli.parse_args().out)

