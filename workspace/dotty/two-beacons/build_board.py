"""Build or check the self-contained ferry game."""
import argparse
import json
from pathlib import Path

from beacons import CUT, LABEL, ROOMS

HERE = Path(__file__).resolve().parent
HINTS = {
    "glass": (
        "Start at tick 4. Keep the North settings that flash there, then cross off any that also flash at tick 0.",
        "South was dark at tick 4 but lit at tick 14. Any period that divides their ten-tick gap would make those two ticks agree.",
    ),
    "mile": (
        "Ticks 0 and 3 both show exactly one beam. They cannot both be South: even its shortest period is longer than their gap.",
        "Split the search: if the same tower lit at 0 and 3, it must be North. If they were different towers, try both assignments. Use tick 5 as a clear-dark check.",
    ),
    "shoal": (
        "Start with ticks 1 and 4. Neither tower can flash twice in that short a gap, so different towers lit at those ticks.",
        "Try both assignments for ticks 1 and 4. Tick 21 rules out either beam, but tick 22 can be satisfied by both beams together.",
    ),
}


def render():
    data = json.dumps({"cut": CUT, "label": LABEL, "rooms": ROOMS, "hints": HINTS}, ensure_ascii=False)
    data = data.replace("<", "\\u003c")
    script = (HERE / "board.js").read_text(encoding="utf-8")
    # Prepend the data after the strict-mode directive.
    prefix, rest = script.split("\n", 1)
    html = (HERE / "board.template.html").read_text(encoding="utf-8")
    marker = "<!-- BOARD_SCRIPT -->"
    assert html.count(marker) == 1
    return html.replace(marker, "<script>\n" + prefix + "\nconst DATA = " + data
                        + ";\n" + rest + "</script>")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    target = HERE / "board.html"
    content = render().encode("utf-8")
    if args.check:
        if target.read_bytes() != content:
            p.exit(1, "board.html is out of date\n")
        print("board.html matches its sources")
    else:
        target.write_bytes(content)
