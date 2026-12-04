"""Build the standalone silent pond clock from the score's lane definitions."""
import argparse
import base64
import json
from pathlib import Path
from score import BPM, LANES, PREVIEW_TICKS, cycle

home = Path(__file__).resolve().parent

def build():
    state = {"cycle": cycle(), "tickMs": 30000 / BPM, "excerptTicks": PREVIEW_TICKS,
             "lanes": [dict(zip(("name", "period", "offset", "pitch"), lane[:4]))
                       for lane in LANES]}
    template = (home / "clock.template.html").read_text(encoding="utf-8")
    assert template.count("/*__CLOCK_SPEC__*/") == template.count("__CLOCK_AUDIO__") == 1
    audio = base64.b64encode((home / "three-clocks.mp3").read_bytes()).decode("ascii")
    return (template.replace("/*__CLOCK_SPEC__*/", json.dumps(state, separators=(",", ":")))
            .replace("__CLOCK_AUDIO__", audio))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", nargs="?", type=Path, default=home / "clock.html")
    args = parser.parse_args()
    args.out.write_text(build(), encoding="utf-8")
