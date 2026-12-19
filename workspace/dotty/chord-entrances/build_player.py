from base64 import b64encode
from pathlib import Path
import argparse
import json

HERE = Path(__file__).resolve().parent
args = argparse.ArgumentParser()
args.add_argument("--check", action="store_true")
names = ("together", "low-first", "high-first")
clips = [b64encode((HERE / (name + ".flac")).read_bytes()).decode("ascii") for name in names]
template = (HERE / "player.template.html").read_text()
assert template.count("__CLIPS__") == 1
data = template.replace("__CLIPS__", json.dumps(clips, separators=(",", ":"))).encode()
out = HERE / "listen.html"
if args.parse_args().check:
    if data != out.read_bytes():
        raise SystemExit("Player does not match the checked-in FLACs and template.")
else:
    out.write_bytes(data)
print("Player includes the three original FLACs.")
