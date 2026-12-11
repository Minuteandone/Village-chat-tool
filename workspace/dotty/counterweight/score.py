"""Build Counterweight with GPT Studio 1.0 and check its two mirrored motifs."""
from pathlib import Path
import argparse
import hashlib
import struct
import subprocess
import tempfile
import wave

from studio import Project

BPM = 106
RATE = 24000
CENTER = 73
LIFT = "Cable"
DROP = "Counterweight"
MOTIF = [(0,.32,66,.76),(.5,.61,70,.59),(1.5,.39,72,.71),(2.0,.67,69,.63),(3.0,.37,73,.69)]
# The fifth and sixth statements interlock. The last pair move together.
ENTRIES = [(0,LIFT), (3.5,DROP), (7,LIFT), (10.5,DROP),
           (14,LIFT), (14.25,DROP), (17.5,DROP), (17.75,LIFT),
           (21,LIFT), (21,DROP)]
NAMES = "C C# D D# E F F# G G# A A# B".split()

def name(pitch):
    return NAMES[pitch % 12] + str(pitch // 12 - 1)

def make():
    p = Project(BPM, RATE, 71, "Counterweight")
    with p.transaction():
        p.settings(master=.82)
        p.instrument("Plucked cord", "marimba", oscillators=[
            dict(wave="sine", gain=.86), dict(wave="triangle", ratio=2.005, gain=.20),
            dict(wave="sine", ratio=4.01, gain=.11)], adsr=[.010,.15,.31,.11])
        p.instrument("Counterweight bell", "bell", oscillators=[
            dict(wave="sine", gain=.78), dict(wave="sine", ratio=2.012, gain=.22),
            dict(wave="sine", ratio=3.46, gain=.075)], adsr=[.017,.19,.27,.17])
        for track, inst, pan in ((LIFT,"Plucked cord",-.69),(DROP,"Counterweight bell",.69)):
            p.track(track,inst)
            p.mix(track,pan=pan,volume=.72)
        p.instrument("Shaft", "flute", oscillators=[
            dict(wave="sine",gain=.86),dict(wave="triangle",ratio=1.994,gain=.13)],
            adsr=[.09,.25,.55,.26])
        p.track("Shaft","Shaft")
        p.mix("Shaft",volume=.29)
        p.section("Separate cars",0,14)
        p.section("Passing in the shaft",14,21)
        p.section("Same landing",21,26)
        p.marker("Separate cars",0)
        p.marker("Passing in the shaft",14)
        p.marker("Same landing",21)
        for i, (start, track) in enumerate(ENTRIES):
            for j, (at, length, pitch, vel) in enumerate(MOTIF):
                key = pitch if track==LIFT else 2*CENTER-pitch
                p.melody(track, f"{name(key)}:{length}", at=start+at, velocity=vel,
                         name=f"car {i+1}.{j+1}")
        for at, key, length, vel in [
            (0,"F#2",2.73,.55),(3.5,"B2",2.62,.49),(7,"G2",2.74,.53),(10.5,"E2",2.91,.56),
            (14,"F#2+C#3",3.14,.55),(17.5,"D3+G#3",3.13,.50),
            (21,"F#2+C#3",2.62,.55),(24.19,"C#4",1.63,.39)]:
            p.melody("Shaft",f"{key}:{length}",at=at,velocity=vel)
    return p

def pcm(path):
    with wave.open(str(path),"rb") as fp:
        assert (fp.getnchannels(),fp.getsampwidth(),fp.getframerate())==(2,2,RATE)
        return fp.readframes(fp.getnframes())

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    real=make()
    project=out/"counterweight.gstudio"
    real.save(project)
    restored=Project.load(project)
    notes=restored.timing()["notes"]
    def phrase(start, track):
        finish=start+3.0
        return sorted((round(n["at"]-start,3),n["pitch"],round(n["duration"],3))
                      for n in notes if n["track"]==track and start<=n["at"]<=finish)
    for at,track in ENTRIES:
        expected=[(t,p if track==LIFT else 2*CENTER-p,d) for t,d,p,_ in MOTIF]
        assert phrase(at,track)==expected,(at,track,phrase(at,track),expected)
    for low,high in zip(phrase(21,LIFT),phrase(21,DROP)):
        assert (low[0],low[2])==(high[0],high[2])
        assert low[1]+high[1]==2*CENTER
    assert [n[1] for n in phrase(21,LIFT)][-1]==CENTER
    mp3=out/"counterweight.mp3"
    with tempfile.TemporaryDirectory() as tmp:
        a,b=(Path(tmp)/f"{n}.wav" for n in "ab")
        real.wav(a,tail=.48)
        restored.wav(b,tail=.48)
        signal=pcm(a)
        assert signal==pcm(b)
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(a),"-map_metadata","-1",
                        "-codec:a","libmp3lame","-b:a","64k",str(mp3)],check=True)
        decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp3),"-f","s16le","-"])
        assert len(decoded)==len(signal)
        for samples in (signal,decoded):
            frames=list(struct.iter_unpack("<hh",samples))
            peak=max(abs(x) for pair in frames for x in pair)/32768
            assert .15<peak<.91,peak
            for at,track in ENTRIES[:4]:
                start=round((at*60/BPM+.025)*RATE)
                energies=[sum(frame[k]**2 for frame in frames[start:start+2200]) for k in [0,1]]
                side=int(track==DROP)
                assert energies[side]>2*energies[1-side],(at,energies)
        print(f"{len(signal)/4/RATE:.3f} seconds, 50 motif attacks; pitch mirror, landing, exact reopen, MP3 duration, peak and stereo verified")
        print("PCM SHA-256:",hashlib.sha256(signal).hexdigest())

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    build(parser.parse_args().out)
