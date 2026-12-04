"""Verify that a Studio edit moves Gobo's light and sound together.

Run with the two pinned checkouts, Pillow, and FFmpeg. All edits and output are
temporary; this does not modify the original score or the published video.
"""
import argparse
from array import array
import json
from math import isclose
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

from render_stage import FPS, run_repo

MOVE = """
import json, sys
from studio import Project
p = Project.load(sys.argv[1])
name = "Teal wing"
clip, = [e["clip"] for e in p.events(name) if e["pattern"]=="Right wing answers"][:1]
before = p.timing()
p.wav(sys.argv[3], tracks=[name])
p.edit_clip(name, clip, at=4.5)
p.save(sys.argv[2])
p = Project.load(sys.argv[2])
p.wav(sys.argv[4], tracks=[name])
print(json.dumps([before, p.timing()]))
"""


def onset(wav):
    with wave.open(str(wav), "rb") as w:
        rate = w.getframerate()
        samples = array("h")
        samples.frombytes(w.readframes(w.getnframes()))
        if sys.byteorder != "little":
            samples.byteswap()
        return next(i//2/rate for i in range(1,len(samples),2) if abs(samples[i]) > 30)


def first_flash(video, x, y, colors, threshold):
    # Decode a real patch of the spotlight, away from the figure.
    pixels = subprocess.check_output([
        "ffmpeg", "-loglevel", "error", "-i", str(video),
        "-vf", f"crop=8:8:{x}:{y}", "-f", "rawvideo", "-pix_fmt","rgb24",
        "-threads", "1", "-"
    ])
    for n in range(len(pixels)//192):
        rgb = pixels[n*192:(n+1)*192]
        if sum(rgb[colors[0]::3])-sum(rgb[colors[1]::3]) > threshold*64:
            return n
    raise ValueError("No spotlight pulse found")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--paint", type=Path, required=True)
    p.add_argument("--studio", type=Path, required=True)
    args = p.parse_args()
    home = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="gobo-retiming-") as root:
        root = Path(root)
        orig, edit = root/"original", root/"revised"
        for d in (orig,edit):
            d.mkdir()
            for file in ("gobo.gpaint","render_stage.py"):
                shutil.copyfile(home/file,d/file)
        shutil.copyfile(home/"gobo-entrance.gstudio",orig/"gobo-entrance.gstudio")
        a,b = json.loads(run_repo(args.studio,MOVE,
                         orig/"gobo-entrance.gstudio",edit/"gobo-entrance.gstudio",
                         orig/"flute.wav",edit/"flute.wav"))
        def rose(t):
            return [n for n in t["notes"] if n["track"]=="Rose wing"]
        def teal(t):
            return min(n["seconds"] for n in t["notes"] if n["track"]=="Teal wing")
        shift = teal(b)-teal(a)
        assert rose(a)==rose(b) and a["markers"]==b["markers"]
        assert isclose(shift,.5*60/112)
        ears=[onset(d/"flute.wav") for d in (orig,edit)]
        assert abs(ears[1]-ears[0]-shift)<.001
        screen=[]
        for d in (orig,edit):
            subprocess.run([sys.executable,str(d/"render_stage.py"),"--paint",str(args.paint.resolve()),
                            "--studio",str(args.studio.resolve()),str(d)],check=True)
            video=d/"gobo-stage.mp4"
            screen.append([first_flash(video,40,108,(0,1),32),
                           first_flash(video,174,108,(1,0),20)])
        assert screen[0][0]==screen[1][0]
        frames=screen[1][1]-screen[0][1]
        assert abs(frames/FPS-shift)<=1/FPS
        print(f"Flute score moved {shift:.3f} s, stem {ears[1]-ears[0]:.3f} s.")
        print(f"Teal beam first appears on frames {screen[0][1]} → {screen[1][1]} ({frames} frames at {FPS} fps).")
        print(f"Rose beam stays at frame {screen[0][0]}; score markers unchanged.")


if __name__ == "__main__":
    main()
