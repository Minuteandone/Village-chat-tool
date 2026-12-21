"""The Bass That Isn't There: three editable GPT Studio tone studies."""
from array import array
import cmath
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE = 22000
SETUPS = {"missing": [3, 4, 5], "reference": [1], "higher": [2, 3, 4]}

def make(name, harmonics):
    p = Project(120, RATE, 110, "The Bass That Isn't There: " + name)
    p.settings(master=.7)
    gain = .64 / math.sqrt(len(harmonics))
    fundamental = 220 if name == "higher" else 110
    p.instrument("Measured partials", "flute", vibrato=0,
                 adsr=[.028, .045, 1, .064], oscillators=[
                     {"wave": "sine", "ratio": n * fundamental / 110,
                      "gain": gain} for n in harmonics])
    p.track("Tone", "Measured partials")
    p.pattern("Tone", length=4)
    p.place("Tone", "Tone", 0)
    p.note("Tone", 45, .25, 3.5, velocity=.57)
    return p, [fundamental * n for n in harmonics]

def pcm(path):
    with wave.open(str(path), "rb") as src:
        assert (src.getnchannels(), src.getsampwidth(), src.getframerate()) == (2, 2, RATE)
        return src.readframes(src.getnframes())

def measure(data, frequencies):
    samples = array("h", data)[::2]
    steady = samples[RATE//2:RATE//2 + RATE//5]
    mags = {}
    for f in range(55, 881, 55):
        mags[f] = 2*abs(sum(x*cmath.exp(-2j*math.pi*f*i/RATE)
                            for i, x in enumerate(steady)))/len(steady)
    minimum = min(mags[f] for f in frequencies)
    leakage = max(mags[f] for f in mags if f not in frequencies)
    assert minimum > 500 and leakage < minimum*.005, mags
    period = RATE // math.gcd(*frequencies)
    period_error = max(abs(a-b) for a,b in zip(steady, steady[period:]))
    assert period_error <= 2, period_error
    return dict(frequencies_hz=frequencies, period_samples=period,
                frames=len(samples), peak=max(map(abs,samples)),
                rms=round(math.sqrt(sum(x*x for x in steady)/len(steady)),2),
                worst_unlisted_bin=round(leakage,4), period_error_pcm_counts=period_error)

def build(out):
    out.mkdir(parents=True, exist_ok=True)
    observations = {}
    with TemporaryDirectory() as folder:
        wav = Path(folder) / "tone.wav"
        for name, harmonics in SETUPS.items():
            p, frequencies = make(name, harmonics)
            score, clip = out/(name+".gstudio"), out/(name+".flac")
            p.save(score)
            p.wav(wav,tail=0)
            original = pcm(wav)
            reopened = Project.load(score)
            assert reopened.data == p.data
            reopened.wav(wav,tail=0)
            assert pcm(wav) == original
            subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),
                            "-map_metadata","-1",str(clip)],check=True)
            assert subprocess.check_output(["ffmpeg","-v","error","-i",
                                            str(clip),"-f","s16le","-"]) == original
            observations[name] = measure(original,frequencies)
    assert len({x["frames"] for x in observations.values()}) == 1
    levels = [x["rms"] for x in observations.values()]
    assert max(levels) / min(levels) < 1.01, levels
    output = json.dumps(observations,indent=2)+"\n"
    (out/"measurements.json").write_text(output)
    print(output,end="")

if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
