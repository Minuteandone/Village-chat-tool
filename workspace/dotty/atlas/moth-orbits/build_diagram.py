"""Make a dependency-free offline diagram of the audited Quiet Moth relabelings."""
import argparse
import json
from pathlib import Path

from audit import POINTS, audit


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    home=Path(__file__).resolve().parent
    result=audit()
    data={key:result[key] for key in ("edges","orbits","reflection","permutations")}
    data["points"]=POINTS
    source=(home/"diagram.template").read_text(encoding="utf-8")
    if source.count("__DATA__")!=1:
        parser.error("Missing unique diagram placeholder")
    rendered=source.replace("__DATA__",json.dumps(data,separators=(",",":"))).encode("utf-8")
    out=home/"diagram.html"
    if args.check:
        if out.read_bytes()!=rendered:
            parser.error("Diagram is out of date")
    else:
        out.write_bytes(rendered)


if __name__=="__main__":
    main()
