"""One melody, with accents that suggest 6/8 or 3/4."""
from array import array
import json
from pathlib import Path
import subprocess
import wave

from studio import Project

OUT = Path(__file__).resolve().parent
SR = 16000
PULSE = .25
MELODY = ("D4", "A4", "E5", "F5", "E5", "A4",
          "C4", "G4", "D5", "E5", "D5", "G4",
          "Bb3", "F4", "C5", "D5", "C5", "F4",
          "A3", "E4", "Bb4", "C5", "Bb4", "E4")
VOICES = {"unmarked": (), "two-steps": (3,), "three-steps": (2, 4)}
PRIMARY = (0, 6, 12, 18)


def pattern(hits, pitch):
    parts = []
    t = 0
    for hit in hits:
        when = hit * PULSE
        if when > t:
            parts.append("-:" + f"{when - t:.5f}")
        parts.append(pitch + ":0.0625")
        t = when + .0625
    return " ".join(parts)


def make_score(name, marks):
    p = Project(60, SR, 611, "Same Six, Different Steps: " + name)
    p.instrument("Glass string", "marimba", oscillators=[
        {"wave":"sine","gain":1,"ratio":1},
        {"wave":"sine","gain":.18,"ratio":2},
        {"wave":"sine","gain":.06,"ratio":3},
    ], adsr=[.006,.058,.22,.08])
    p.track("Glass string","Glass string")
    p.melody("Glass string"," ".join(note+":0.25" for note in MELODY),name="24 fixed plucks")
    p.mix("Glass string",volume=.24,pan=.25)
    if name != "unmarked":
        p.instrument("Wood block", "marimba", oscillators=[
            {"wave":"sine","gain":.78,"ratio":1},
            {"wave":"sine","gain":.35,"ratio":2.7},
            {"wave":"sine","gain":.15,"ratio":4.14},
        ], adsr=[.003,.025,.10,.023])
        p.track("Downbeat", "Wood block")
        p.melody("Downbeat", pattern(PRIMARY,"D3"), name="First pulse of every six")
        p.mix("Downbeat",volume=.22,pan=-.25)
        p.track("Inner accents","Wood block")
        p.melody("Inner accents",pattern([head + mark for head in PRIMARY for mark in marks],"A3"),
                 name="Group starts within each six")
        p.mix("Inner accents",volume=.16 if len(marks)==1 else .113137085,pan=-.25)
    return p


def export(name, p):
    project, wav, flac = (OUT / (name + ext) for ext in (".gstudio",".wav",".flac"))
    p.save(project)
    reopened=Project.load(project)
    assert p.render().tobytes()==reopened.render().tobytes()
    reopened.wav(wav)
    with wave.open(str(wav),"rb") as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate())==(2,2,SR)
        raw=f.readframes(f.getnframes())
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),str(flac)],check=True)
    assert raw == subprocess.check_output(["ffmpeg","-v","error","-i",str(flac),"-f","s16le","-"])
    wav.unlink()
    return array("h",raw)


def run():
    takes={name:export(name,make_score(name,marks)) for name,marks in VOICES.items()}
    two,three=takes["two-steps"],takes["three-steps"]
    assert len(two)==len(three)==len(takes["unmarked"])
    assert max(abs(v) for take in takes.values() for v in take)<30000
    found=[]
    frames_per_pulse=round(SR*PULSE)
    for i in range(len(MELODY)):
        lo=2*i*frames_per_pulse
        hi=lo+2*frames_per_pulse
        positions=[j for j,(a,b) in enumerate(zip(two[lo:hi],three[lo:hi])) if a!=b]
        if positions:
            found.append(i)
            assert max(positions)//2 < SR*.095, (i,max(positions))
    wanted=[i for i in range(len(MELODY)) if i%6 in (2,3,4)]
    assert found==wanted,(found,wanted)
    assert two[2*len(MELODY)*frames_per_pulse:]==three[2*len(MELODY)*frames_per_pulse:]
    data={"sample_rate_hz":SR,"frames":len(two)//2,"pulse_seconds":PULSE,"fixed_plucks":len(MELODY),
          "accent_pulses_in_group_1_based":{"two-steps":[1,4],"three-steps":[1,3,5]},
          "different_intervals_1_based":[i+1 for i in found],
          "max_delta_pcm":max(abs(a-b) for a,b in zip(two,three))}
    (OUT/"measurements.json").write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps(data))


if __name__=="__main__":
    run()
