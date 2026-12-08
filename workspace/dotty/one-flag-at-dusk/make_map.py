"""Build One Flag at Dusk’s standalone touch edition from the terminal room data."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from flags import ROOMS

HERE=Path(__file__).resolve().parent

def build(out):
    template=(HERE/"map.html.in").read_text(encoding="utf-8")
    data=json.dumps([asdict(r) for r in ROOMS],ensure_ascii=True).replace("<","\\u003c")
    out.write_text(template.replace("/* ROOMS */",data),encoding="utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path,nargs="?",default=HERE/"harbor.html")
    build(p.parse_args().out)
