"""Make a GPT Studio practice recording: three cues and one vacant beat."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
import wave

from desk import SCORE
from studio import Project


BPM, RATE = 96, 24000
BEAT = RATE * 60 // BPM
TRACKS = {"B":"Bell", "K":"Knock"}


def make():
    p = Project(BPM, RATE, 804, "The Missing Fourth")
    with p.transaction():
        p.settings(master=.75)
        p.instrument("Quay glass", "bell", oscillators=[
            dict(wave="sine",gain=.68), dict(wave="sine",gain=.22,ratio=2.37),
            dict(wave="sine",gain=.14,ratio=4.12),
        ], adsr=[.006,.12,.24,.10])
        p.instrument("Oak", "marimba", oscillators=[
            dict(wave="triangle",gain=.85), dict(wave="sine",gain=.25,ratio=2.13),
            dict(wave="sine",gain=.20,ratio=4.69),
        ], adsr=[.002,.046,.15,.042])
        p.track("Bell","Quay glass"); p.mix("Bell",volume=.62,pan=-.29)
        p.track("Knock","Oak"); p.mix("Knock",volume=.62,pan=.29)
        for phrase,(cues,rule) in enumerate(SCORE):
            at = phrase*4
            p.section(f"Phrase {phrase+1}",at,at+4)
            p.marker(f"Phrase {phrase+1}: {rule}",at)
            for beat,cue in enumerate(cues):
                pitch, length = ("A5", .42) if cue=="B" else ("D3", .15)
                p.melody(TRACKS[cue],f"{pitch}:{length}",at=at+beat,velocity=.83)
    return p


def pcm(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate()) == (2,2,RATE)
        return f.readframes(f.getnframes())


def trim_to_card(data):
    size = len(SCORE)*4*BEAT*4
    if len(data)>size:
        assert not any(data[size:])
    return data[:size].ljust(size,b"\0")


def verify_exact_cues(data):
    frames = list(struct.iter_unpack("<hh",data))
    for i,(cues,_) in enumerate(SCORE):
        for j,cue in enumerate(cues+" "):
            start = (i*4+j)*BEAT
            chunk = frames[start:start+BEAT]
            if cue==" ":
                assert not any(a or b for a,b in chunk)
            else:
                left,right = [sum(f[c]**2 for f in chunk) for c in range(2)]
                expected,other = (left,right) if cue=="B" else (right,left)
                assert expected > 1_000_000_000 and expected > 1.7*other
                assert all(abs(a)<30000 and abs(b)<30000 for a,b in chunk)


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    a = make()
    project = out/"the-missing-fourth.gstudio"
    a.save(project)
    b = Project.load(project)
    assert a.timing()["notes"] == b.timing()["notes"]
    assert len(b.timing()["notes"]) == len(SCORE)*3
    with tempfile.TemporaryDirectory() as tmp:
        raw, reopen = Path(tmp)/"raw.wav", Path(tmp)/"reopen.wav"
        a.wav(raw,tail=1.6)
        b.wav(reopen,tail=1.6)
        source = trim_to_card(pcm(raw))
        assert source == trim_to_card(pcm(reopen))
        verify_exact_cues(source)
        mp3=out/"the-missing-fourth.mp3"
        subprocess.run(["ffmpeg","-v","error","-y","-f","s16le","-ar",str(RATE),
                        "-ac","2","-i","-","-map_metadata","-1","-c:a","libmp3lame",
                        "-b:a","32k",str(mp3)],input=source,check=True)
        decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp3),"-f","s16le","-"])
        assert len(decoded)==len(source)
        frames=list(struct.iter_unpack("<hh",decoded))
        for i in range(len(SCORE)):
            start=(i*4+3)*BEAT+RATE//10
            assert max(abs(x) for f in frames[start:start+BEAT-RATE//5] for x in f) < 15
    print(f"{len(source)/4/RATE:.3f} seconds. All 18 cues and all six vacant fourth beats verified; the reopened project rendered exactly.")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path)
    build(cli.parse_args().out)
