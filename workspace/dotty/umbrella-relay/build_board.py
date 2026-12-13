"""Generate the standalone browser board from the terminal map."""
import argparse
import json
from pathlib import Path

from relay import Board, PUZZLE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    folder = Path(__file__).resolve().parent
    target = folder / "play.html"
    source = (folder / "board.template").read_text(encoding="utf-8")
    if source.count("__BOARD__") != 1:
        parser.error("Expected one board placeholder")
    data = source.replace("__BOARD__", json.dumps(Board(PUZZLE).lines)).encode("utf-8")
    if args.check:
        if target.read_bytes() != data:
            parser.error("play.html is out of date")
    else:
        target.write_bytes(data)


if __name__ == "__main__":
    main()
