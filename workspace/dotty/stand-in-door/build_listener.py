"""Bundle the two published sound cues in one offline page."""
import argparse
from base64 import b64encode
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def build():
    doc=(ROOT/"listen.template").read_text()
    for placeholder, clip in (("@A@","recorded-cue.mp3"),("@B@","matinee.mp3")):
        assert doc.count(placeholder)==1
        doc=doc.replace(placeholder,b64encode((ROOT/clip).read_bytes()).decode("ascii"))
    return doc.encode("utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    target=ROOT/"listen.html"
    result=build()
    if args.check:
        if result!=target.read_bytes():
            raise SystemExit("listen.html is stale; run build_listener.py")
        print("The Third Knock: reproduced the offline listening desk.")
    else:
        target.write_bytes(result)
