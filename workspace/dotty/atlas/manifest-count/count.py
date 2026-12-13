"""Count weight values from villagegpt JSON manifests without reading the weights."""
import argparse
import hashlib
import json
from math import prod
from pathlib import Path

GROUPS = {"tok": "token_embedding", "pos": "position_embedding",
          "blocks": "transformer", "lnf": "final_norm", "head": "output"}


def unique(items):
    out = {}
    for key, value in items:
        if key in out:
            raise ValueError(f"duplicate JSON key: {key!r}")
        out[key] = value
    return out


def report(raw):
    doc = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(doc, dict):
        raise ValueError("expected a JSON object")
    tensors = doc.get("tensors")
    if not isinstance(tensors, dict) or not tensors:
        raise ValueError("expected a nonempty tensors object")
    rows = []
    totals = dict.fromkeys([*GROUPS.values(), "other"], 0)
    for name, item in tensors.items():
        if not isinstance(item, dict) or item.get("dtype") != "f32":
            raise ValueError(f"{name!r}: only float32 tensors are supported")
        dims, offset = item.get("shape"), item.get("offset")
        if (not isinstance(dims, list) or any(type(n) is not int or n <= 0 for n in dims)
                or type(offset) is not int or offset < 0):
            raise ValueError(f"{name!r}: invalid shape or offset")
        n = prod(dims)
        totals[GROUPS.get(name.split(".")[0], "other")] += n
        rows.append((offset,n,name))
    end = 0
    for offset,n,name in sorted(rows):
        if offset != end:
            raise ValueError(f"{name!r}: expected byte offset {end}, found {offset}")
        end += 4*n
    return {"manifest_sha256": hashlib.sha256(raw).hexdigest(),
            "tensors": len(rows), "values": sum(totals.values()),
            "weight_bytes": end, "groups": totals}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        reports = [dict(file=p.name, **report(p.read_bytes())) for p in args.manifest]
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Manifest count: {exc}\n")
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    main()
