"""Build the offline listening desk from the two lossless recordings."""
import argparse
import base64
from pathlib import Path
import struct
import subprocess

HERE = Path(__file__).resolve().parent

def recording(name):
    flac = (HERE / (name + ".flac")).read_bytes()
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i",
                                   "pipe:0", "-f", "s16le", "pipe:1"], input=flac)
    frames = [l for l, r in struct.iter_unpack("<hh", pcm)]
    assert len(frames) == 93500
    return base64.b64encode(flac).decode(), frames[5500:5901]

def plot(label, samples, period):
    path = " ".join(f"{20+i},{64-v/100:.2f}" for i, v in enumerate(samples))
    guides = ''.join(f'<path d="M{x} 12v104" stroke="#94aba4" stroke-dasharray="4 4"/>'
                     f'<text x="{x}" y="135" text-anchor="middle" fill="#faf0dd">{x-20}</text>'
                     for x in (20, 120, 220, 320, 420))
    return (f'<figure><figcaption>{label}: repeats every {period} samples</figcaption>'
            f'<svg viewBox="0 0 440 144" aria-hidden="true">'
            f'{guides}<polyline points="{path}" stroke="#a8e1cc" fill="none"/>'
            '</svg></figure>')

def render():
    a, x = recording("two-pipes")
    b, y = recording("three-pipes")
    assert x[:200] == x[100:300] and y[:200] == y[200:400]
    assert y[:200] != y[100:300]
    html = (HERE / "listen.template.html").read_text()
    return (html.replace("@A@", a).replace("@B@", b)
            .replace("@PLOTS@", plot("Take A", x, 100) + plot("Take B", y, 200)))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = HERE / "listen.html"
    generated = render()
    if args.check:
        if output.read_text() != generated:
            parser.exit(1, "Listening desk is stale.\n")
        print("Verified both lossless embeds and waveform repeats.")
    else:
        output.write_text(generated)
