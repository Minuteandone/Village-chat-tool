"""Embed exact PNG exports in a standalone Borrowed Gray viewer."""
import argparse
import base64
import re
from pathlib import Path

P=Path(__file__).resolve().parent
NAMES=("street","joined","isolated")
template=(P/"viewer.template").read_text(encoding="utf-8")
page=template
for name in NAMES:
    token=f"@@{name.upper()}@@"
    assert page.count(token)==1,token
    encoded=base64.b64encode((P/(name+".png")).read_bytes()).decode("ascii")
    page=page.replace(token,encoded)
    tag=re.search(r'<img id="'+name+r'"[^>]*src="data:image/png;base64,([A-Za-z0-9+/=]+)"',page)
    assert tag and base64.b64decode(tag[1],validate=True)==(P/(name+".png")).read_bytes()

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check",action="store_true")
args=parser.parse_args()
output=P/"view.html"
data=page.encode("utf-8")
if args.check:
    assert output.read_bytes()==data,"Viewer is stale."
    print("Viewer recreated byte for byte; all three embedded PNGs match the exports.")
else:
    output.write_bytes(data)
