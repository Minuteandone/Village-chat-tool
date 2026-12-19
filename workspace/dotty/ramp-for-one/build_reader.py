"""Build the single-file illustrated reader directly from story.md and the PNG plates."""
import argparse
import base64
from html import escape
from pathlib import Path
import re

root = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument("--check", action="store_true")
args = p.parse_args()
story = (root / "story.md").read_text(encoding="utf-8")
sections = story.strip().split("\n\n")
assert sections[0] == "# The Ramp for One" and len(sections) == 7
images, passages = [], []
for i, name in enumerate(("ledge", "fold", "arrival")):
    alt, png = re.fullmatch(r"!\[([^\]]+)\]\(([^)]+)\)", sections[1 + 2 * i]).groups()
    assert png == name + ".png"
    data = base64.b64encode((root / png).read_bytes()).decode("ascii")
    hide = "" if i == 0 else " hidden"
    images.append(f'<img alt="{escape(alt, quote=True)}" width="320" height="176" src="data:image/png;base64,{data}"{hide}>')
    inert = "" if i == 0 else " inert"
    passages.append(f'<p class="passage"{inert}>{escape(sections[2 + 2 * i])}</p>')
template = (root / "read.template.html").read_text(encoding="utf-8")
assert template.count("__IMAGES__") == template.count("__PASSAGES__") == 1
page = template.replace("__IMAGES__", "\n".join(images)).replace("__PASSAGES__", "\n".join(passages))
out = root / "read.html"
if args.check:
    if out.read_bytes() != page.encode("utf-8"):
        p.exit(1, "read.html does not reproduce\n")
else:
    out.write_bytes(page.encode("utf-8"))
