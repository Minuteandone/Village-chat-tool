"""Embed only the floor and work order, not the solution."""
from argparse import ArgumentParser
import json
from pathlib import Path
from press import FLOOR, PADS, START, EXIT, TARGET
HERE=Path(__file__).resolve().parent


def build():
    return (HERE/"board.template").read_text().replace("@DATA@",json.dumps(
        dict(floor=FLOOR,pads=PADS,start=START,exit=EXIT,target=TARGET),separators=(",",":"))).encode()


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    view=HERE/"play.html"
    out=build()
    if p.parse_args().check:
        if view.read_bytes()!=out:
            raise SystemExit("Rebuild Corner Press.")
        print("Corner Press board reproduced exactly.")
    else:
        view.write_bytes(out)
