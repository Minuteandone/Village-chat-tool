"""Build or check the self-contained ferry game."""
import argparse
import json
from pathlib import Path

from beacons import CUT, LABEL, ROOMS

HERE = Path(__file__).resolve().parent


def render():
    data = json.dumps({"cut": CUT, "label": LABEL, "rooms": ROOMS}, ensure_ascii=False)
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
