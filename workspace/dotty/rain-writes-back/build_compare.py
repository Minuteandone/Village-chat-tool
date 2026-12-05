"""Bundle the simulator, controls, and five Python-generated starting hills."""
import argparse
import json
from pathlib import Path
from rain import H, W, run

BASE = Path(__file__).resolve().parent
SEEDS = (17, 24, 41, 168, 911)
COUNT = 150


def presets():
    result = {}
    for seed in SEEDS:
        hill, _, drops = run(seed, COUNT, 0)
        result[seed] = {"heights": [x for row in hill for x in row],
                        "sources": [d.route[0][0] for d in drops]}
    return {"width": W, "height": H, "presets": result}


def build():
    text = (BASE / "compare.template.html").read_text(encoding="utf-8")
    for token, replacement in (
        ("/*__MODEL__*/", (BASE / "compare-model.cjs").read_text(encoding="utf-8")),
        ("/*__HILLS__*/", json.dumps(presets(), separators=(",", ":"))),
    ):
        assert text.count(token) == 1
        text = text.replace(token, replacement)
    return text


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", nargs="?", type=Path, default=BASE / "compare.html")
    p.parse_args().output.write_text(build(), encoding="utf-8")
