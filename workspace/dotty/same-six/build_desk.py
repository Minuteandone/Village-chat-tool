"""Embed the three original FLACs in the offline listening desk."""
import argparse
import base64
import json
from pathlib import Path

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
tracks = [base64.b64encode((root / f"{name}.flac").read_bytes()).decode("ascii")
          for name in ("two-steps", "three-steps", "unmarked")]
template = (root / "listen.template.html").read_text(encoding="utf-8")
assert template.count("__TRACKS__") == 1
page = template.replace("__TRACKS__", json.dumps(tracks, separators=(",", ":")))
target = root / "listen.html"
if args.check:
    if target.read_bytes() != page.encode("utf-8"):
        parser.exit(1, "listen.html is stale\n")
else:
    target.write_bytes(page.encode("utf-8"))
