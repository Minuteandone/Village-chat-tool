"""Render and verify an original GPT Studio tuning comparison."""
from array import array
from hashlib import sha256
from math import sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
import wave

from studio import Project

RATE = 12000
RATIOS = {"aligned": 1.5, "tempered": 2**(7 / 12)}
SPAN = 4
ROOT = 220
BASE_PARTIAL = 3 * ROOT


def project(label, ratio, partials_only=False):
    score = Project(120, RATE, 601, "The Fifth That Breathes: " + label)
    sound = [("Root", 1., 3.), ("Fifth", ratio, 2. * ratio)]
    with score.transaction():
        score.settings(master=.65)
        for name, first, overtone in sound:
            oscs = [{"wave": "sine", "ratio": overtone, "gain": .45}]
            if not partials_only:
                oscs.insert(0, {"wave": "sine", "ratio": first, "gain": .55})
            score.instrument(name, "flute", oscillators=oscs, adsr=[.07,.025,1.,.075], vibrato=0)
            score.track(name, name)
            score.pattern(name, length=SPAN * 2)
            score.place(name, name, 0)
            score.note(name, "A3", 0, SPAN * 2 - .16, velocity=.65)
    return score


def read(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getframerate(), f.getsampwidth(), f.getnchannels()) == (RATE, 2, 2)
        return f.readframes(f.getnframes())


def slice_pcm(raw):
    samples = array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()
    return samples[::2]


def local_rms(raw, at):
    x = slice_pcm(raw)[round((at-.04)*RATE):round((at+.04)*RATE)]
    return sqrt(sum(v*v for v in x)/len(x))


def render(root):
    evidence = {}
    beat = abs(BASE_PARTIAL - 2 * RATIOS["tempered"] * ROOT)
    window = (0.5 / beat, 1.0 / beat)
    with TemporaryDirectory() as tmp:
        wav = Path(tmp)/"render.wav"
        for label,ratio in RATIOS.items():
            score = project(label, ratio)
            src = root/(label+".gstudio")
            lossless = root/(label+".flac")
            score.save(src)
            score.wav(wav, tail=0)
            raw = read(wav)
            assert len(raw) == SPAN*RATE*4
            loaded = Project.load(src)
            assert score.data == loaded.data
            loaded.wav(wav, tail=0)
            assert read(wav) == raw
            subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-map_metadata","-1",
                            "-compression_level","12",str(lossless)],check=True)
            assert subprocess.check_output(["ffmpeg","-v","error","-i",str(lossless),
                                            "-f","s16le","-"]) == raw
            ref = project(label,ratio,partials_only=True)
            ref.wav(wav,tail=0)
            partial = read(wav)
            lo,hi = (local_rms(partial, at) for at in window)
            evidence[label] = {"fifth_hz":ratio*ROOT,"upper_partial_hz":2*ratio*ROOT,
                               "beat_hz":abs(BASE_PARTIAL-2*ratio*ROOT),
                               "isolated_pair_rms_around_first_dip":round(lo,3),
                               "isolated_pair_rms_around_first_crest":round(hi,3),
                               "frames":SPAN*RATE,"pcm_sha256":sha256(raw).hexdigest()}
        assert .97 < evidence["aligned"]["isolated_pair_rms_around_first_dip"]/evidence["aligned"]["isolated_pair_rms_around_first_crest"] < 1.03
        assert evidence["tempered"]["isolated_pair_rms_around_first_dip"] < evidence["tempered"]["isolated_pair_rms_around_first_crest"]*.1
    result={"rate":RATE, "root_hz":ROOT, "root_partial_hz":BASE_PARTIAL,
            "analysis_centers_seconds":[round(v,6) for v in window],"versions":evidence}
    (root/"study.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    return result


if __name__=="__main__":
    print(json.dumps(render(Path(__file__).resolve().parent), indent=2))
