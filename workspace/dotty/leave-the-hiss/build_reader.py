"""Generate the standalone reader from the story, verified cues and exact FLACs."""
import argparse
from base64 import b64encode
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def build():
    read = (ROOT / "README.md").read_text(encoding="utf-8")
    story = read.split("\n---\n", 1)[0].split("\n\n", 2)[2].strip()
    paragraphs = [re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", escape(p))
                  for p in story.split("\n\n")]
    cue = json.loads((ROOT / "cue-report.json").read_text())
    end = cue["frames"]
    kept = cue["takes"]["keep-gap"]["onset_frames"]
    closed = cue["takes"]["close-gap"]["onset_frames"]
    assert len(kept) == len(closed) == 11 and kept[:6] == closed[:6]
    gap = kept[5] + (kept[6] - kept[5]) // 2
    assert gap == closed[6] and gap not in kept

    def marks(points):
        return "".join(f'<i class="{kind}" style="--at:{100*frame/end:.6f}%"></i>'
                       for kind, frame in points)

    template = (ROOT / "reader.template").read_text(encoding="utf-8")
    substitutions = {
        "STORY": "\n".join("<p>"+p+"</p>" for p in paragraphs),
        "KEEP_MARKS": marks([("mark", p) for p in kept] + [("empty", gap)]),
        "CLOSE_MARKS": marks([("mark", p) for p in closed]),
        "KEEP_AUDIO": b64encode((ROOT / "keep-gap.flac").read_bytes()).decode(),
        "CLOSE_AUDIO": b64encode((ROOT / "close-gap.flac").read_bytes()).decode(),
    }
    return re.sub(r"@@([A-Z_]+)@@", lambda m: substitutions[m[1]], template).encode()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    target = ROOT / "read.html"
    data = build()
    if args.check:
        if target.read_bytes() != data:
            raise SystemExit("Standalone reader did not reproduce.")
    else:
        target.write_bytes(data)
    print("Verified standalone reader and exact source FLACs.")
