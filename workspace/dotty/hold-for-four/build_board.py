"""Embed the clock-free engine and terminal score in the offline board."""
import argparse
import json
from pathlib import Path

from desk import SCORE, NAMES, RULES


HERE = Path(__file__).resolve().parent


def build():
    markup = (HERE/"board.template").read_text(encoding="utf-8")
    engine = (HERE/"board.js").read_text(encoding="utf-8").strip()
    arguments = ", ".join(json.dumps(value) for value in (SCORE, NAMES, RULES))
    return markup.replace("@@ENGINE@@", f"{engine}(document, {arguments});").encode("utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    page = HERE/"play.html"
    data = build()
    if args.check:
        if page.read_bytes() != data:
            raise SystemExit("Stale Hold for Four board; run build_board.py")
    else:
        page.write_bytes(data)
