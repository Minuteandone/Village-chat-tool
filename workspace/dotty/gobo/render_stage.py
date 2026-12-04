"""Animate GPT Paint layers using note and marker timing from GPT Studio."""
import argparse
from bisect import bisect_right
from math import ceil, sin, pi
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

from PIL import Image, ImageDraw

FPS = 12
SCORE = '''
from pathlib import Path
import json, sys
from studio import Project
p = Project.load(sys.argv[1])
p.wav(sys.argv[2])
print(json.dumps(p.timing()))
'''
ART = '''
from pathlib import Path
import sys
from gpt_paint import Canvas
c = Canvas.load(sys.argv[1])
assert (c.width,c.height)==(112,82)
for i,layer in enumerate(c.layers):
    Path(sys.argv[2],f"layer{i}.rgba").write_bytes(layer["pixels"])
print(len(c.layers))
'''


def run_repo(root, code, *argv):
    env = dict(os.environ, PYTHONPATH=str(root.resolve()))
    return subprocess.check_output([sys.executable, "-S", "-B", "-c", code, *map(str, argv)], env=env)


def frame(t, timing, layers, attacks):
    flash = timing["markers"]["Purple flash"]["seconds"]
    reopen = timing["markers"]["Wings reopen"]["seconds"]

    def pulse(track):
        starts = attacks[track]
        i = bisect_right(starts, t + 1/(2*FPS))
        return max(0, 1 - abs(t - starts[i-1])/.20) if i else 0

    hop = max(0,min(1,(t-reopen)/.44))
    height = round(6*sin(pi*hop))
    dim = flash + .34 <= t < reopen - .04
    pink, teal = pulse("Rose wing"), pulse("Teal wing")
    out = Image.alpha_composite(*layers[:2])
    brush = Image.new("RGBA", out.size)
    draw = ImageDraw.Draw(brush)
    draw.polygon([(56,15),(62,15),(43,65),(9,65)],fill=(222,81,139,round(76*pink)))
    draw.polygon([(63,15),(70,15),(103,65),(69,65)],fill=(81,212,192,round(76*teal)))
    out.alpha_composite(brush)
    if flash-.04 <= t < flash+.34:
        brush = Image.new("RGBA", out.size)
        ImageDraw.Draw(brush).polygon([(53,14),(74,14),(95,65),(24,65)],fill=(155,91,211,125))
        out.alpha_composite(brush)

    for index, pivot, power in [(2,54,pink),(3,59,teal)]:
        width = .14 if flash-.04 <= t < reopen-.04 else 1-.42*power
        if width == 1 and not height:
            out.alpha_composite(layers[index])
        else:
            inv = (1/width,0,pivot-pivot/width,0,1,height)
            out.alpha_composite(layers[index].transform(out.size,Image.Transform.AFFINE,inv,
                                                         resample=Image.Resampling.NEAREST))
    for i in (4,5):
        out.alpha_composite(layers[i], (0,-height))
    out.alpha_composite(layers[6])
    if dim:
        out = Image.blend(out,Image.new("RGBA",out.size,(15,12,27,255)),.86)
    return out.convert("RGB")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--paint", type=Path, required=True)
    p.add_argument("--studio", type=Path, required=True)
    p.add_argument("output",type=Path)
    args = p.parse_args()
    here = Path(__file__).resolve().parent
    args.output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        wav = tmp/"mix.wav"
        timing = json.loads(run_repo(args.studio, SCORE, here/"gobo-entrance.gstudio",wav))
        count = int(run_repo(args.paint,ART,here/"gobo.gpaint",tmp))
        assert count == 7
        layers = [Image.frombytes("RGBA",(112,82),(tmp/f"layer{i}.rgba").read_bytes()) for i in range(count)]
        attacks = {track:sorted({n["seconds"] for n in timing["notes"] if n["track"]==track})
                   for track in ("Rose wing","Teal wing")}
        with wave.open(str(wav),"rb") as w:
            frames = ceil(w.getnframes()/w.getframerate()*FPS)
        assert frames > 0
        assert frame(6.45,timing,layers,attacks).getpixel((57,44))[0] < 50
        assert frame(7.25,timing,layers,attacks).getpixel((57,39))[0] > 100
        for i in range(frames):
            frame(i/FPS,timing,layers,attacks).resize((224,164),Image.Resampling.NEAREST).save(tmp/f"{i:03}.png")
        subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error",
                        "-framerate",str(FPS),"-i",str(tmp/"%03d.png"),"-i",str(wav),
                        "-c:v","libx264","-pix_fmt","yuv420p","-crf","28","-c:a","aac",
                        "-b:a","48k","-movflags","+faststart",str(args.output/"gobo-stage.mp4")],check=True)


if __name__ == "__main__":
    main()
