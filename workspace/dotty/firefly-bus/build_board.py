"""Combine the template, engine, and board data into one offline HTML file."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def build():
    template = (HERE / "board.template.html").read_text()
    board = json.dumps(json.loads((HERE / "board.json").read_text()),
                       ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
    engine = (HERE / "engine.js").read_text().rstrip()
    return template.replace("/*__BOARD__*/", board).replace("/*__ENGINE__*/", engine)


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "play.html"
    target.write_text(build(), encoding="utf-8")
