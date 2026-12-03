#!/usr/bin/env python3
"""Stage the original Foundry sprites against the synthesized countdown score."""
import argparse
import math
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont
import render

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from foundry_portraits import DESIGNS

W, H, FPS = 320, 180, 24
BEAT = 60 / render.TEMPO
END = render.BEATS * BEAT + render.TAIL
COLORS = {
    "ink": "#292237", "plum": "#472d48", "velvet": "#573347",
    "wine": "#683b50", "coral": "#e87f6c", "gold": "#f6ba73",
    "cream": "#ffedc8", "mint": "#80c5a4", "paper": "#f4d0a2",
    "wood": "#a15d54", "darkwood": "#844c4b",
}
TXT = ImageFont.load_default(size=11)
MICRO = ImageFont.load_default(size=8)
BIG = ImageFont.load_default(size=19)


def label(d, xy, words, font=TXT, color="cream", anchor="mm"):
    d.text(xy, words, font=font, fill=COLORS[color], anchor=anchor)


def sprite(d, name, x, floor, stride=4, squash=0, face=False):
    rows = DESIGNS[name]
    ink = "#292237"
    palette = {
        "#": ink, "o": ink,
        "@": COLORS["coral" if name == "Tick" else "mint"],
        "+": COLORS["cream" if name == "Tick" else "gold"],
    }
    base_y = floor - len(rows) * stride + squash
    for j, row in enumerate(rows):
        y = base_y + j * stride - round(squash * j / max(1, len(rows) - 1))
        ny = y + stride - 1
        if j + 1 < len(rows):
            ny -= round(squash * (j + 1) / (len(rows) - 1)) - round(squash * j / (len(rows) - 1))
        for i, ch in enumerate(row):
            if ch in palette:
                color = palette[ch]
                if face and ch == "o":
                    d.line((x+i*stride, y+2, x+i*stride+stride-1, y+2), fill=color)
                else:
                    d.rectangle((x+i*stride, y, x+(i+1)*stride-1, ny), fill=color)


def background():
    im = Image.new("RGB", (W, H), COLORS["plum"])
    d = ImageDraw.Draw(im)
    d.ellipse((44, 25, 282, 182), fill=COLORS["velvet"])
    d.ellipse((75, 36, 251, 154), fill=COLORS["wine"])
    d.rectangle((0, 127, W, 153), fill=COLORS["wood"])
    for i in range(-30, 360, 37):
        d.line((i, 127, 160 + round((i-160)*1.27), 154), fill=COLORS["darkwood"])
    d.line((0, 127, 319, 127), fill=COLORS["paper"])
    d.rectangle((0, 154, W, H), fill=COLORS["ink"])
    for left in (True, False):
        side = lambda x: x if left else W-1-x
        for i, width in enumerate((29, 23, 16, 9)):
            d.polygon([(side(i*5), 0), (side(width+13), 0),
                       (side(width), 61-i*7), (side(width+3), 124), (side(i*5), 127)],
                      fill=("#753744", "#8e434a", "#ac5250", "#c7645a")[i])
        ribbon = sorted((side(0), side(25)))
        d.line((ribbon[0], 65, ribbon[1], 65), fill=COLORS["gold"], width=2)
    label(d, (160, 16), "THE AWKWARD COUNTDOWN", BIG)
    label(d, (160, 31), "LITTLE GUY FOUNDRY   /   POCKET STAGE", MICRO, "gold")
    return im


def near(notes, t, max_age):
    for beat, pitch, length, v in reversed(notes):
        age = t - beat * BEAT
        if 0 <= age < max_age:
            return age, pitch, length, v
    return None


def frame(t, backdrop, parts):
    im = backdrop.copy()
    d = ImageDraw.Draw(im)
    beat_now = t / BEAT
    tick = near(parts["tick"], t, .20)
    breath = near(parts["bellows"], t, .29)
    kazoo = near(parts["kazoo"], t, .19)
    bell = near(parts["bell"], t, .58)
    landing = round(7 * math.sin(math.pi * tick[0] / .20)) if tick else 0
    squeeze = round(4 * math.sin(math.pi * breath[0] / .29)) if breath else 0
    foot = 131 - landing - (round(10 * math.sin(math.pi * bell[0] / .58)) if bell else 0)
    d.ellipse((82, 130, 129, 137), fill=COLORS["darkwood"])
    d.ellipse((199, 130, 245, 137), fill=COLORS["darkwood"])
    sprite(d, "Tick", 77, foot, face=20 <= beat_now < 22)
    sprite(d, "Puff", 192, 131, squash=squeeze)
    if breath:
        age = breath[0]
        for j in range(3):
            x = 249 + round(43 * age) + j * 4
            y = 107 - round(28 * age) - j * 4
            d.line((x, y, x+3, y), fill=COLORS["mint"])
    # The kazoo stays visible between syllables; its note blooms on each entrance.
    x, y = 128, foot - 18
    d.polygon([(x, y), (x+17, y-2), (x+19, y+4), (x, y+3)], fill=COLORS["gold"])
    if kazoo:
        dx = round(25 * kazoo[0])
        dy = round(36 * kazoo[0]) + (kazoo[1]-63)//2
        xx, yy = x+22+dx, y-dy
        d.ellipse((xx, yy, xx+4, yy+3), fill=COLORS["cream"])
        d.line((xx+4, yy+1, xx+4, yy-6), fill=COLORS["cream"])
        d.line((xx+4, yy-6, xx+7, yy-4), fill=COLORS["cream"])
    if bell:
        words = "DING!"
        for i in range(8):
            ang = i * math.tau / 8
            r = 23 + 16 * bell[0] / .58
            x0, y0 = 105 + math.cos(ang)*r, 101 + math.sin(ang)*r
            d.line((x0, y0, x0+math.cos(ang)*5, y0+math.sin(ang)*5),
                   fill=COLORS["gold"], width=2)
    elif 19.5 <= beat_now < 22:
        words = "..."
    elif beat_now >= 22.95:
        words = "!"
    elif beat_now >= 18:
        words = ("3", "2", "1")[min(2, int((beat_now-18)*2))]
    else:
        words = str(3 - int(beat_now % 3))
    d.rounded_rectangle((80, 48, 132, 69), radius=5, fill=COLORS["ink"],
                        outline=COLORS["gold"], width=1)
    label(d, (106, 58), words, TXT)
    label(d, (106, 146), "TICK", MICRO)
    label(d, (220, 146), "PUFFLING", MICRO)
    for i in range(8):
        x = 64 + i * 25
        d.rounded_rectangle((x, 165, x+16, 168), radius=2,
                            fill=COLORS["gold" if beat_now >= i * 3 else "plum"])
    return im


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    parts = render.score()
    bg = background()
    with tempfile.TemporaryDirectory() as tmp:
        audio = Path(tmp) / "score.wav"
        import wave
        with wave.open(str(audio), "wb") as wav:
            wav.setparams((1, 2, render.RATE, 0, "NONE", "not compressed"))
            wav.writeframes(render.synthesize(parts))
        captions = Path(__file__).with_name("pocket-stage.en.vtt")
        caption_input, caption_stream = [], []
        if captions.is_file():
            caption_input = ["-i", str(captions)]
            caption_stream = [
                "-map", "2:s:0", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
                "-metadata:s:s:0", "handler_name=English captions", "-disposition:s:0", "0",
            ]
        p = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
             "-video_size", f"{W}x{H}", "-framerate", str(FPS), "-i", "pipe:0",
             "-i", str(audio), *caption_input, "-map", "0:v:0", "-map", "1:a:0",
             "-vf", "scale=640:360:flags=neighbor",
             "-c:v", "libx264", "-preset", "slow", "-crf", "26", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "36k", *caption_stream, "-movflags", "+faststart", "-shortest", str(out)],
            stdin=subprocess.PIPE,
        )
        with p.stdin:
            for i in range(math.ceil(END * FPS)):
                p.stdin.write(frame(i/FPS, bg, parts).tobytes())
        if p.wait():
            raise SystemExit("FFmpeg could not render the performance")


if __name__ == "__main__":
    main()
