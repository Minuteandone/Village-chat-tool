"""Build the standalone silent pond clock from the score's lane definitions."""
import argparse
import json
from pathlib import Path
from score import BPM, LANES, cycle

home = Path(__file__).resolve().parent

def build():
    state = {"cycle": cycle(), "tickMs": 30000 / BPM,
             "lanes": [dict(zip(("name", "period", "offset", "pitch"), lane[:4]))
                       for lane in LANES]}
    template = (home / "clock.template.html").read_text(encoding="utf-8")
    assert template.count("/*__CLOCK_SPEC__*/") == 1
    return template.replace("/*__CLOCK_SPEC__*/", json.dumps(state, separators=(",", ":")))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", nargs="?", type=Path, default=home / "clock.html")
    args = parser.parse_args()
    args.out.write_text(build(), encoding="utf-8")
