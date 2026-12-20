"""Make the offline listening desk from the exact three lossless exports."""
from pathlib import Path
import argparse
import base64
import json
import re

P=Path(__file__).resolve().parent
text=(P/"desk.template").read_text(encoding="utf-8")
names={"DRY":"dry","NEAR":"near-wall","FAR":"far-wall"}
for token,name in names.items():
    token=f"@@{token}@@"
    assert text.count(token)==1
    text=text.replace(token,base64.b64encode((P/(name+".flac")).read_bytes()).decode("ascii"))
data=json.loads(re.search(r'<script id="clips" type="application/json">(.*?)</script>',text)[1])
assert set(data)==set(names.values())
for name,value in data.items():
    assert base64.b64decode(value,validate=True)==(P/(name+".flac")).read_bytes()
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--check",action="store_true")
output=P/"listen.html"
if p.parse_args().check:
    assert output.read_bytes()==text.encode("utf-8"),"Stale listening desk."
    print("Listening desk rebuilt byte for byte; all three FLACs embedded exactly.")
else:
    output.write_bytes(text.encode("utf-8"))
