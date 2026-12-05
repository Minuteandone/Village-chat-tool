#!/usr/bin/env python3
"""Build three GPT Paint turn cycles. Run with the pinned Paint checkout on PYTHONPATH."""
import argparse
from pathlib import Path
import tempfile

from gpt_paint import Canvas

NAMES = ("Midpoint flip", "Held flip", "Edge-on turn")
SQUISH = (1, 0.76, 0.42, 0.11, -0.35, -0.76, -1)
BACKGROUND = "#192637"
WIDTH, HEIGHT, ROW = 64, 144, 48


def make():
    page = Canvas(WIDTH, HEIGHT, BACKGROUND, quality=1)
    page.add_layer("Registration marks")
    for y in (0, ROW, 2 * ROW):
        page.rectangle((4, y + 38, 60, y + 39), "#40536a")
        page.rectangle((32, y + 37, 33, y + 41), "#d1a778")
    for i, name in enumerate(NAMES):
        y = i * ROW
        def poly(points, color):
            return dict(op="polygon", points=[(x, y + dy) for x, dy in points], color=color)
        page.add_object(name, [
            poly([(13, 18), (23, 21), (26, 14), (40, 14), (48, 23), (42, 31),
                  (24, 30), (17, 26)], "#95d2cd"),
            poly([(21, 22), (38, 17), (34, 28), (26, 28)], "#4ca39e"),
            poly([(48, 21), (56, 23), (47, 26)], "#f1b575"),
            dict(op="rectangle", box=(43, y + 18, 45, y + 20), color="#102031"),
        ], pivot=(32, y + 23))
    for frame in range(7):
        page.add_frame(duration=220 if frame in (0, 6) else 100)
    for name, ease in zip(NAMES, ("linear", "step")):
        page.keyframe(name, 0, {"sx": 1}, ease)
        page.keyframe(name, 6, {"sx": -1})
    for frame, scale in enumerate(SQUISH):
        page.keyframe(NAMES[2], frame, {"sx": scale})
    return page


def bounds_width(rgba, row):
    color = bytes.fromhex(BACKGROUND[1:]) + b"\xff"
    xs = [x for y in range(row * ROW + 10, row * ROW + 35) for x in range(WIDTH)
          if rgba[4 * (y * WIDTH + x):4 * (y * WIDTH + x + 1)] != color]
    return max(xs) - min(xs) + 1 if xs else 0


def frame_check(page):
    before = tuple(page.frame_image(n) for n in range(7))
    widths = [[bounds_width(rgba, row) for rgba in before] for row in range(3)]
    assert min(widths[0]) >= 40
    assert min(widths[1]) >= 40
    split = WIDTH * ROW * 4
    assert all(before[n][split:2 * split] == before[0][split:2 * split] for n in range(6))
    assert before[6][split:2 * split] != before[0][split:2 * split]
    assert 0 < widths[2][3] <= 7 and min(widths[2]) == widths[2][3]
    assert widths[2][0] == widths[2][-1] and widths[2][0] >= 40
    print("Bird widths by frame:", widths)
    return before


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    page = make()
    before = frame_check(page)
    project = args.output / "paper-bird.gpaint"
    page.save(project)
    reopened = Canvas.load(project)
    assert before == tuple(reopened.frame_image(i) for i in range(7))
    reopened.contact_sheet(args.output / "paper-bird-sheet.png", columns=7)
    reopened.export_animation(args.output / "paper-bird.apng")
    with tempfile.TemporaryDirectory() as tmp:
        again = Path(tmp) / "paper-bird-sheet.png"
        page.contact_sheet(again, columns=7)
        assert again.read_bytes() == (args.output / again.name).read_bytes()


if __name__ == "__main__":
    main()
