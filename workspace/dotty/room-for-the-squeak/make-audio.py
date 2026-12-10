"""Turn the bakery-door story into two editable, lossless audio cuts."""
import argparse
import math
from pathlib import Path
import random
import struct
import subprocess
import tempfile
import wave

from studio import Project

RATE = 16000
HINGE_START = .08
KNOCK = {"with-the-wait": 2.08, "trimmed": .45}
TAIL = .35


def components():
    rng = random.Random(104)
    phase = 0.
    hinge = []
    n = round(RATE * .32)
    for i in range(n):
        x = i / (n-1)
        hz = 520 + 1450*x**1.7 + 73*math.sin(x*math.tau*5)
        phase += math.tau*hz/RATE
        envelope = math.sin(math.pi*x)**1.3
        chatter = .67 + .33*math.sin(math.tau*(9*x+3*x*x))
        voice = math.sin(phase) + .23*math.sin(2*phase) + .1*math.sin(3*phase)
        hinge.append(.36*envelope*chatter*voice + .045*envelope*rng.uniform(-1,1))
    knock = []
    for i in range(round(RATE * .18)):
        t = i/RATE
        fade = min(1, t/.0015, max(0, (.18-t)/.02))
        sound = sum(gain * math.sin(math.tau*f*t) * math.exp(-d*t)
                    for f, gain, d in [(303,.25,36),(812,.23,48),(1622,.15,77),(2739,.10,85)])
        knock.append(fade*(sound + .19*math.exp(-185*t)*rng.uniform(-1,1)))
    return hinge, knock


def write_component(path, signal):
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        w.writeframes(b"".join(struct.pack("<h", round(v*32767)) for v in signal))


def render(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="door-cuts-") as tmp:
        work = Path(tmp)
        assets = {"Hinge": work/"hinge.wav", "Brass plate": work/"plate.wav"}
        for (name, path), signal in zip(assets.items(), components()):
            write_component(path, signal)
        raw = {}
        for take, onset in KNOCK.items():
            p = Project(60, RATE, 104, f"Bakery door / {take}")
            for (name, path), at in zip(assets.items(), (HINGE_START, onset)):
                p.import_audio(name, path)
                p.audio_clip(name, name, at=at)
                p.marker(name, at)
            end = round(onset+TAIL, 2)
            p.save(directory/(take+".gstudio"))
            wav = work/(take+".wav")
            Project.load(directory/(take+".gstudio")).wav(wav, end=end)
            flac = directory/(take+".flac")
            subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-i",str(wav),
                            "-c:a","flac","-map_metadata","-1",str(flac)],check=True)
            with wave.open(str(wav)) as reader:
                assert reader.getparams()[:4] == (2, 2, RATE, round(end*RATE))
                raw[take] = reader.readframes(reader.getnframes())
            decoded = subprocess.check_output(["ffmpeg","-nostdin","-v","error",
                                               "-i",str(flac),"-f","s16le","-"])
            assert decoded == raw[take], "FLAC export changed samples"
        long, short = raw["with-the-wait"], raw["trimmed"]
        first, second = (round(t*RATE)*4 for t in (.44, 2.07))
        assert long[first:second] == bytes(second-first), "Trim touches a sound"
        assert short == long[:first]+long[second:], "Audio differs beyond the removed gap"
        print("The two FLACs decode identically after removing 26,080 silent frames from the long take.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    render(parser.parse_args().output)
