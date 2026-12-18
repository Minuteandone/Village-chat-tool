"""Make four edit-friendly UI cues in GPT Studio; verify the exported PCM."""
from array import array
from hashlib import sha256
import json
from pathlib import Path
import sys
import wave

from studio import Project

RATE = 16000
# Notes have durations in beats, at 120 BPM. The final number is a relative velocity.
CUES = {
    "select": (.30, [("E5", 0, .09, .50)]),
    "swap": (.52, [("C5", 0, .10, .55), ("G4", .14, .14, .48)]),
    "accept": (.94, [("C5", 0, .15, .55), ("E5", .16, .15, .53), ("G5", .34, .33, .48)]),
    "reset": (.72, [("E5", 0, .13, .47), ("C5", .16, .13, .46), ("G4", .32, .16, .42)]),
}

def make(name, length, notes):
    p = Project(120, RATE, 203, f"Quiet UI: {name}")
    with p.transaction():
        p.settings(master=.29)
        p.instrument("Paper bell", "flute",
            oscillators=[{"wave":"sine","ratio":1.0,"gain":.78},
                         {"wave":"sine","ratio":2.0,"gain":.15},
                         {"wave":"sine","ratio":3.0,"gain":.07}],
            adsr=[.006,.025,.36,.054], vibrato=0)
        p.track("Cue", "Paper bell")
        p.pattern("Cue", length=length)
        p.place("Cue", "Cue", 0)
        for pitch, start, duration, velocity in notes:
            p.note("Cue", pitch, start, duration, velocity=velocity)
    return p

def read(path):
    with wave.open(str(path), "rb") as f:
        assert (f.getframerate(), f.getsampwidth(), f.getnchannels()) == (RATE, 2, 2)
        return f.readframes(f.getnframes())

def build(root):
    evidence = {}
    for name, (length, notes) in CUES.items():
        source = root / (name + ".gstudio")
        wav = root / (name + ".wav")
        p = make(name, length, notes)
        p.save(source)
        p.wav(wav, tail=.08)
        expected = read(wav)
        loaded = Project.load(source)
        assert loaded.data == p.data
        loaded.wav(wav, tail=.08)
        pcm = read(wav)
        assert pcm == expected
        s = array("h")
        s.frombytes(pcm)
        if sys.byteorder == "big":
            s.byteswap()
        peak = max(abs(x) for x in s)
        assert 300 < peak < 12000 and s[0] == s[1] == 0
        assert not any(s[-64:]), (name, list(s[-10:]))
        evidence[name] = dict(frames=len(s)//2, rate=RATE, peak_pcm=peak,
                              attack_ms=[round(n[1]*500) for n in notes],
                              pcm_sha256=sha256(pcm).hexdigest())
    (root / "manifest.json").write_text(json.dumps(evidence, indent=2)+"\n", encoding="utf-8")
    return evidence

if __name__ == "__main__":
    print(json.dumps(build(Path(__file__).resolve().parent), indent=2))
