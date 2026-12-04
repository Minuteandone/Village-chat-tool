"""Build the downloadable Light Booth HTML without installing dependencies."""
from pathlib import Path
import argparse

HERE = Path(__file__).resolve().parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("output", type=Path, nargs="?", default=HERE/"play.html")
args = p.parse_args()
template = (HERE/"board.html.in").read_text(encoding="utf-8")
for name, filename in [("ENGINE", "desk.js"), ("CONTROLS", "controls.js")]:
    marker = f"<!-- {name} -->"
    assert template.count(marker) == 1
    code = (HERE/filename).read_text(encoding="utf-8")
    assert "</script" not in code.lower()
    template = template.replace(marker, f"<script>{code}</script>")
args.output.write_text(template, encoding="utf-8")
