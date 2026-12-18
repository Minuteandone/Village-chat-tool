"""Build the offline desk from exact GPT Studio lossless full and pair renders."""
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from build_study import RATIOS, project, read

HERE = Path(__file__).resolve().parent


def build():
    meta = json.loads((HERE/"study.json").read_text())
    clips = {}
    with TemporaryDirectory() as d:
        wave = Path(d)/"pair.wav"
        flac = Path(d)/"pair.flac"
        for label,ratio in RATIOS.items():
            src = HERE/(label+".flac")
            raw = subprocess.check_output(["ffmpeg","-v","error","-i",str(src),"-f","s16le","-"])
            assert sha256(raw).hexdigest() == meta["versions"][label]["pcm_sha256"]
            score = project(label,ratio,partials_only=True)
            score.wav(wave,tail=0)
            samples = read(wave)
            assert len(samples) == len(raw)
            subprocess.run(["ffmpeg","-y","-v","error","-i",str(wave),"-map_metadata","-1",
                            "-compression_level","12",str(flac)],check=True)
            assert subprocess.check_output(["ffmpeg","-v","error","-i",str(flac),"-f","s16le","-"]) == samples
            for role,f in (("full",src),("pair",flac)):
                clips[label+"-"+role] = b64encode(f.read_bytes()).decode("ascii")
    assert len({sha256(x.encode()).digest() for x in clips.values()})==4
    template = (HERE/"listen.template").read_text()
    assert template.count("@@CLIPS@@")==template.count("@@META@@")==1
    return template.replace("@@CLIPS@@",json.dumps(clips)).replace("@@META@@",json.dumps(meta))


if __name__=="__main__":
    page = build()
    dest = HERE/"listen.html"
    if sys.argv[1:] == ["--check"]:
        assert dest.read_text()==page
        print("Reproduced all four exact embedded audio mixes.")
    else:
        dest.write_text(page)
