"""Build the portable board from the terminal puzzle's data."""
import argparse
import json
from pathlib import Path
from press import START, GOAL, STAMPS

HERE = Path(__file__).resolve().parent


def render():
    data = dict(start="".join(START), goal="".join(GOAL), stamps=STAMPS)
    source = (HERE / "board.template").read_text(encoding="utf-8")
    assert source.count("@MODEL@") == 1
    return source.replace("@MODEL@", json.dumps(data, separators=(",", ":"))).encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    target = HERE / "play.html"
    if parser.parse_args().check:
        if target.read_bytes() != render():
            raise SystemExit("Rebuild the Second Impression board")
        print("Second Impression board reproduced exactly.")
    else:
        target.write_bytes(render())
