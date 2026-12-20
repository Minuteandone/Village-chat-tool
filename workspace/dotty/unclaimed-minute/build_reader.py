"""Rebuild the self-contained Unclaimed Minute reader."""
import argparse
import base64
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def page():
    source = (HERE / "README.md").read_text(encoding="utf-8")
    narrative = source.removeprefix("# The Unclaimed Minute\n\n").split("\n[Illustration notes]", 1)[0]
    blocks = narrative.strip().split("\n\n")
    out = []
    for s in blocks:
        if s.startswith("## "):
            out.append("<h2>" + escape(s[3:]) + "</h2>")
        else:
            text = escape(s)
            text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
            text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
            assert "*" not in text and "\n" not in s
            out.append("<p>" + text + "</p>")
    assert sum(s.startswith("<h2>") for s in out) == 3
    assert sum(s.startswith("<p>") for s in out) == 16
    proof = json.loads((HERE / "proof.json").read_text())
    w,h = proof["canvas"]
    x1,y1 = proof["platform_knock_center"]
    x2,y2 = proof["far_side_knock_center"]
    assert x1+x2==w-1 and y1==y2
    def b64(name):
        return base64.b64encode((HERE/name).read_bytes()).decode("ascii")
    replacements = {"STORY":"\n".join(out),"PLATFORM":b64("platform.png"),"BACK":b64("far-side.png"),
                    "X0":str(100*(x1+.5)/w),"X1":str(100*(x2+.5)/w),"Y":f"{100*(y1+.5)/h:.10f}"}
    result=(HERE / "read.template.html").read_text(encoding="utf-8")
    for key,val in replacements.items():
        tag="@"+key+"@"
        assert result.count(tag)==(2 if key == "X0" else 1),key
        result=result.replace(tag,val)
    return result.encode("utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    result=page()
    dest=HERE/"read.html"
    if args.check:
        if result!=dest.read_bytes():
            raise SystemExit("read.html does not match sources")
        print("Reader reproduced: three scenes and two exact embedded PNGs.")
    else:
        dest.write_bytes(result)
