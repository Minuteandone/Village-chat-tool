"""Build the self-contained Snow in the Reed comparison."""
import argparse
from base64 import b64encode
from math import pi, cos
from pathlib import Path

HERE=Path(__file__).resolve().parent


def render():
    tpl=(HERE/"listen.template").read_text(encoding="utf-8")
    split=4*(440*2**((61-69)/12))-1100
    pulse=" ".join(f"{12+376*i/240:.3f},{84-70*abs(cos(pi*split*i/480)):.3f}" for i in range(241))
    mapping={
        "@EQUAL@":b64encode((HERE/"equal.mp3").read_bytes()).decode("ascii"),
        "@PURE@":b64encode((HERE/"five-four.mp3").read_bytes()).decode("ascii"),
        "@PULSE@":pulse,
    }
    for key,value in mapping.items():
        assert tpl.count(key)==1
        tpl=tpl.replace(key,value)
    return tpl.encode("utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    target=HERE/"listen.html"
    data=render()
    if p.parse_args().check:
        if target.read_bytes()!=data:
            raise SystemExit("Rebuild Snow in the Reed's offline listener")
        print("Snow in the Reed listener reproduced exactly.")
    else:
        target.write_bytes(data)
