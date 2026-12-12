"""Draw Case Six's two postcard fronts with GPT Paint."""
import argparse
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from studio import Canvas


HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 352, 224
PITCH = 10
TOP = 63
PALETTES = {
    "frog": ("front", 0, "CLOAKROOM CORRIDOR", "#d5dfb1", "#4f6845", "#263f33", "#9ab473"),
    "kettle": ("right", 2, "BUTTONS CORRIDOR", "#edcda5", "#855337", "#57382e", "#d99561"),
}


def draw(kind):
    side, axis, corridor, tint, ink, dark, key = PALETTES[kind]
    model = json.loads((HERE / "model.json").read_text(encoding="utf-8"))
    rows = model[side]
    silhouette = {(v[axis], v[1]) for v in model["voxels"]}
    assert silhouette == {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "#"}
    left = (WIDTH - len(rows[0]) * PITCH) // 2
    p = Canvas(WIDTH, HEIGHT, "#272d29")
    p.add_layer("Paper and case frame")
    p.rectangle((9, 9, 343, 215), "#fff0cb", "#8a6c50", 2)
    p.rectangle((24, 47, 328, 175), tint, ink, 2)
    p.stroke([(24, 39), (328, 39)], ink, width=1)
    p.stroke([(24, 183), (328, 183)], ink, width=1)
    for x, y, sx, sy in ((29, 52, 1, 1), (323, 52, -1, 1), (29, 170, 1, -1), (323, 170, -1, -1)):
        p.stroke([(x, y + 10*sy), (x, y), (x + 10*sx, y)], ink, width=1)
    p.add_layer("Print grain")
    rng = Random(56)
    for _ in range(400):
        x, y = rng.randrange(15, 338), rng.randrange(12, 212)
        p.rectangle((x, y, x+1, y+1), "#73553620")

    p.add_layer("Silhouette from the same cubes")
    for x, y in sorted(silhouette):
        px, py = left + x*PITCH, TOP + y*PITCH
        p.rectangle((px, py, px+PITCH, py+PITCH), dark)
        p.rectangle((px+1, py+1, px+PITCH-1, py+PITCH-1), ink)
        if (x, y-1) not in silhouette:
            p.stroke([(px+1, py+1), (px+PITCH-1, py+1)], key, width=1)

    p.add_layer("Museum type and stamp mark")
    p.text(24, 24, "MUSEUM OF SMALL THINGS", dark)
    p.text(270, 24, "CASE 06", dark)
    p.text(24, 191, corridor, dark)
    p.text(230, 191, "POSTCARD SERIES", dark)
    p.ellipse((300, 81, 316, 97), None, ink, 1)
    p.stroke([(304, 89), (312, 89)], ink, width=1)
    p.stroke([(308, 85), (308, 93)], ink, width=1)
    return p, rows, left


def archive_members(path):
    with ZipFile(path) as project:
        return {name: project.read(name) for name in project.namelist()}


def render_to(out, kind):
    p, rows, left = draw(kind)
    png = out / f"postcard-{kind}.png"
    project = out / f"postcard-{kind}.gpaint"
    p.export(png)
    p.save(project)
    with TemporaryDirectory() as temp:
        reopened = Path(temp) / "reopened.png"
        copy = Canvas.load(project)
        copy.export(reopened)
        assert png.read_bytes() == reopened.read_bytes()
    # Revealing the paper under the art changes exactly the expected cells.
    copy.active = next(i for i, layer in enumerate(copy.layers)
                       if layer["name"] == "Silhouette from the same cubes")
    copy.configure(visible=False)
    cells = 0
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            px, py = left+x*PITCH+PITCH//2, TOP+y*PITCH+PITCH//2
            assert (p.sample(px, py, merged=True) != copy.sample(px, py, merged=True)) == (char == "#")
            cells += 1
    return cells


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    if args.check:
        with TemporaryDirectory() as temp:
            tmp = Path(temp)
            checks = sum(render_to(tmp, kind) for kind in PALETTES)
            for kind in PALETTES:
                name = "postcard-" + kind
                assert (tmp / (name+".png")).read_bytes() == (args.out / (name+".png")).read_bytes()
                assert archive_members(tmp / (name+".gpaint")) == archive_members(args.out / (name+".gpaint"))
        print(f"{checks} silhouette cells checked; PNGs and editable project contents rebuild exactly.")
    else:
        args.out.mkdir(parents=True, exist_ok=True)
        for kind in PALETTES:
            render_to(args.out, kind)


if __name__ == "__main__":
    main()
