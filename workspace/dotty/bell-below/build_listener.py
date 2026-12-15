"""Build the self-contained The Bell Below the Bell comparison."""
import argparse
from base64 import b64encode
from pathlib import Path

HERE=Path(__file__).resolve().parent


def render():
    tpl=(HERE/"listen.template").read_text(encoding="utf-8")
    mapping={
        "@WITH@":b64encode((HERE/"with-bottom.mp3").read_bytes()).decode("ascii"),
        "@WITHOUT@":b64encode((HERE/"without-bottom.mp3").read_bytes()).decode("ascii"),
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
            raise SystemExit("Rebuild The Bell Below the Bell's offline listener")
        print("The Bell Below the Bell listener reproduced exactly.")
    else:
        target.write_bytes(data)
