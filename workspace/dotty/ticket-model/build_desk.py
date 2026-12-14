"""Embed the original training lines in the standalone context desk."""
import argparse
import json
from pathlib import Path
from ticket import training

HERE = Path(__file__).resolve().parent


def build():
    html=(HERE/"desk.template").read_text()
    assert html.count("@DATA@")==1
    return html.replace("@DATA@",json.dumps(training()).replace("<","\\u003c")).encode("utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    out=HERE/"desk.html"
    data=build()
    if args.check:
        if out.read_bytes()!=data:
            raise SystemExit("desk.html is stale; run build_desk.py")
        print("The Ticket Model Forgot: reproduced the desk with all training lines.")
    else:
        out.write_bytes(data)
