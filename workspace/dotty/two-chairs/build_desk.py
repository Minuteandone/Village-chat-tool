"""Embed and verify both original FLACs in the offline desk."""
import argparse
import base64
import json
from pathlib import Path

root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("--check",action="store_true")
opts=parser.parse_args()
raw=[(root/(n+".flac")).read_bytes() for n in ("stepwise","phrases")]
assert all(x.startswith(b"fLaC") for x in raw)
data=[base64.b64encode(x).decode("ascii") for x in raw]
template=(root/"listen.template.html").read_text(encoding="utf-8")
assert template.count("@AUDIO@")==1
content=template.replace("@AUDIO@",json.dumps(data,separators=(",",":"))).encode("utf-8")
target=root/"listen.html"
if opts.check:
    if target.read_bytes()!=content:
        parser.exit(1,"listen.html is stale\n")
    print("Listening desk reproduced with both original FLACs.")
else:
    target.write_bytes(content)
