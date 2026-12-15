"""Embed both playback clips into the offline listening desk."""
import argparse
import base64
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def build():
    met=json.loads((HERE/"report.json").read_text())
    stride=met["clip_seconds"]+met["gap_seconds"]
    data={"duration":met["duration_seconds"],"starts":[i*stride for i in range(len(met["conditions"]))],
          "files":[base64.b64encode((HERE/name).read_bytes()).decode() for name in ("linear.mp3","equal-power.mp3")]}
    content=(HERE/"listener.template").read_text(encoding="utf-8")
    if content.count("__CLIPS__")!=1:
        raise ValueError("Expected exactly one clip placeholder")
    return content.replace("__CLIPS__",json.dumps(data,separators=(",",":"))).encode("utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    dst=HERE/"listen.html"
    result=build()
    if args.check:
        if dst.read_bytes()!=result:
            raise SystemExit("listen.html does not match the current source files")
        print("Reproduced: Crossfade Relay listening desk")
    else:
        dst.write_bytes(result)
