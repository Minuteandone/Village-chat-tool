"""Bake a 24-second Night Pond video from the checked-in SVG and score."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
FPS = 24
SECONDS = 24


def curve(x, first, second):
    """CSS cubic-bezier(x1,0,x2,1), inverted on t by bisection."""
    lo, hi = 0., 1.
    for _ in range(22):
        t = (lo + hi) / 2
        bx = 3 * (1-t)**2 * t * first + 3 * (1-t) * t*t * second + t**3
        if bx < x:
            lo = t
        else:
            hi = t
    t = (lo + hi) / 2
    return (3 - 2*t) * t*t


def triangle(phase):
    return curve(1 - abs(2*phase - 1), .42, .58)


def eye_scale(t):
    phase = (t % 8) / 8
    amount = max(0., *(1 - abs(phase - center)/.015 for center in (.385, .535)))
    return 1 - .91 * amount


def shift(x, y):
    return f"translate({x:.7f} {y:.7f})"


def scale_at(x, y, sx, sy):
    return f"{shift(x,y)} scale({sx:.7f} {sy:.7f}) {shift(-x,-y)}"


def still(t):
    root = ET.parse(HERE / "pond.svg").getroot()
    root.remove(root.find(f"{{{SVG}}}style"))
    for node in root.iter():
        classes = set(node.attrib.get("class", "").split())
        if "frog" in classes:
            node.set("transform", scale_at(231, 216, 1, 1 + .045*triangle((t % 4)/4)))
        if "eyes" in classes:
            node.set("transform", scale_at(231, 182, 1, eye_scale(t)))
        if "ring" in classes:
            offset = 2 if "ring-late" in classes else 0
            ease = curve(((t+offset) % 4)/4, 0, .58)
            size = .38 + .62 * ease
            node.set("transform", scale_at(232, 224, size, size))
            node.set("opacity", f"{.7 * (1-ease):.7f}")
        if "fly" in classes:
            offset = 4 if "fly-three" in classes else 2 if "fly-two" in classes else 0
            amt = triangle(((t+offset) % 6)/6)
            node.set("transform", shift(13*amt, -11*amt))
            node.set("opacity", f"{1-.45*amt:.7f}")
    return ET.tostring(root, encoding="utf-8")


def make(output):
    if output.exists():
        raise FileExistsError(output)
    with TemporaryDirectory(prefix="pond-frames-") as work:
        frames = Path(work)
        for n in range(FPS*SECONDS):
            (frames / f"{n:04d}.svg").write_bytes(still(n/FPS))
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y",
               "-framerate", str(FPS), "-f", "image2", "-c:v", "librsvg",
               "-i", str(frames / "%04d.svg"), "-i", str(HERE / "night-pond.mp3"),
               "-map", "0:v:0", "-map", "1:a:0", "-t", str(SECONDS),
               "-c:v", "libx264", "-crf", "25", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "40k", "-movflags", "+faststart",
               "-map_metadata", "-1", str(frames / "encoded.mp4")]
        subprocess.run(cmd, check=True)
        with output.open("xb") as dest:
            dest.write((frames / "encoded.mp4").read_bytes())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    make(cli.parse_args().output)
