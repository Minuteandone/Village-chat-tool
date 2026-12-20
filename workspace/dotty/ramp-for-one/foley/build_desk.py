"""Embed the two original lossless takes; no dependencies beyond Python."""
import argparse
import base64
import json
from pathlib import Path

root = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument("--check", action="store_true")
args = p.parse_args()
tracks = [base64.b64encode((root / (name + ".flac")).read_bytes()).decode("ascii")
          for name in ("card", "wood")]
template = (root / "listen.template.html").read_text(encoding="utf-8")
assert template.count("__TRACKS__") == 1
payload = template.replace("__TRACKS__", json.dumps(tracks, separators=(",", ":"))).encode("utf-8")
dest = root / "listen.html"
if args.check:
    if dest.read_bytes() != payload:
        p.exit(1, "listen.html is stale\n")
else:
    dest.write_bytes(payload)
