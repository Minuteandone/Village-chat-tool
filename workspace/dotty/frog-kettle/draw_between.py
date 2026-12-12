"""Draw and verify the 45-degree view of Case Six in GPT Paint."""
import argparse
import json
from math import sqrt
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from studio import Canvas

from draw_postcards import archive_members


HERE = Path(__file__).resolve().parent
COLORS = {"#b1cf8d": "#e5dcb7", "#deb180": "#b29b86",
          "#8fa875": "#aea995", "#b48a5a": "#726b67"}
PATTERN = re.compile(r'<rect x="(\d+)" y="(\d+)" width="(\d+)" height="16" fill="(#[a-f0-9]{6})"/>')


def strips():
    svg = subprocess.check_output(
        ["node", "-e", "process.stdout.write(require('./turntable.cjs')"
         ".showShape(require('./model.json'),45,false))"], cwd=HERE, text=True
    )
    runs = PATTERN.findall(svg)
    assert "".join(m.group() for m in PATTERN.finditer(svg)) == svg and runs
    return [(int(x), int(y), int(w), COLORS[color]) for x, y, w, color in runs]


def check_angle(runs):
    voxels = json.loads((HERE / "model.json").read_text(encoding="utf-8"))["voxels"]
    measured = {(col, (y-16)//16) for x, y, w, _ in runs for col in range(x, x+w)}
    # Independent corner projection: at 45 degrees, x and z contribute
    # equally, and each unit cube projects to an interval of width sqrt(2).
    intervals = [[] for _ in range(10)]
    for x, row, z in voxels:
        intervals[row].append(((x+z-14)/sqrt(2), (x+z-12)/sqrt(2)))
    expected = {(col, row) for col in range(320) for row in range(10)
                if any(lo <= (col+.5-160)/16 < hi for lo, hi in intervals[row])}
    assert measured == expected
    assert 0 < len(measured) < 3200


def draw(out):
    runs = strips()
    check_angle(runs)
    p = Canvas(352, 224, "#24282a")
    p.add_layer("Instant film border")
    p.rectangle((15, 9, 337, 215), "#ece0c2", "#8f7f69", 2)
    p.rectangle((27, 20, 325, 184), "#262c32", "#4b4849", 1)
    p.add_layer("Light from Ada’s desk")
    p.polygon([(28, 81), (170, 29), (324, 44), (324, 146), (29, 170)], "#30353c")
    p.polygon([(29, 124), (174, 62), (324, 56), (324, 119), (29, 149)], "#383a40")
    p.stroke([(35, 169), (317, 169)], "#53504c", width=1)
    p.add_layer("Case Six, 45 degrees")
    for x, y, w, color in runs:
        left = 46 + x*(13/16)
        top = 35 + (y-16)*(13/16)
        p.rectangle((left, top, left+w*(13/16), top+13), color)
        if w >= 6:
            p.stroke([(left+1, top+12), (left+w*(13/16)-1, top+12)], "#4d4a47", width=1)
    p.add_layer("Len’s pencil note")
    p.text(30, 194, "CASE 06   /   AFTER CLOSING", "#544a44")
    p.text(274, 194, "MY COPY", "#544a44")
    png, project = out/"after-closing.png", out/"after-closing.gpaint"
    p.export(png)
    p.save(project)
    reopened = Canvas.load(project)
    with TemporaryDirectory() as temp:
        result = Path(temp)/"reopen.png"
        reopened.export(result)
        assert result.read_bytes() == png.read_bytes()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check:
        with TemporaryDirectory() as temp:
            out = Path(temp)
            draw(out)
            assert (out/"after-closing.png").read_bytes() == (HERE/"after-closing.png").read_bytes()
            assert archive_members(out/"after-closing.gpaint") == archive_members(HERE/"after-closing.gpaint")
        print("All 3,200 midpoint samples match the turntable; photograph and editable layers rebuild exactly.")
    else:
        draw(HERE)


if __name__ == "__main__":
    main()
