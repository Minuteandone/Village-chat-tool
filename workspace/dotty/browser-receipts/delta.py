"""Compare two Browser Receipts snapshots without double-counting retests."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

from receipts import make_report, read_inputs


def counts(rows):
    return dict(sorted(Counter(x["status"] for x in rows.values()).items()))


def compare(before, after):
    old = {r["path"]: r for r in before["pages"]}
    new = {r["path"]: r for r in after["pages"]}

    def match(row):
        return row["status"] == "identical_to_logged_chrome_build"

    def pins(row):
        return sorted({e["commit"] for e in row["exact"] if e.get("blob") and e["blob"] == row["current_blob"]})

    result = {
        "from": before["comparison_commit"], "to": after["comparison_commit"],
        "before_pages": len(old), "after_pages": len(new),
        "before_statuses": counts(old), "after_statuses": counts(new),
        "added_pages": sorted(new.keys() - old.keys()),
        "removed_pages": sorted(old.keys() - new.keys()),
        "started_matching": [], "stopped_matching": [], "updated_and_matching": [],
        "other_status_changes": [],
    }
    for path in sorted(old.keys() | new.keys()):
        a, b = old.get(path), new.get(path)
        if b and match(b) and (not a or not match(a)):
            result["started_matching"].append({
                "path": path, "previous": a["status"] if a else "not_cataloged",
                "matching_commits": pins(b),
            })
        elif a and match(a) and (not b or not match(b)):
            result["stopped_matching"].append({
                "path": path, "current": b["status"] if b else "not_cataloged",
            })
        elif a and b and match(a) and match(b) and a["current_blob"] != b["current_blob"]:
            result["updated_and_matching"].append({"path": path, "matching_commits": pins(b)})
        elif a and b and a["status"] != b["status"]:
            result["other_status_changes"].append({
                "path": path, "previous": a["status"], "current": b["status"],
            })
    return result


def load(repo, ref):
    rev = subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}"],
        text=True).strip()
    log, paths = read_inputs(repo, rev)
    return make_report(log, paths, repo, rev)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--git", type=Path, required=True)
    p.add_argument("before")
    p.add_argument("after")
    opt = p.parse_args()
    print(json.dumps(compare(load(opt.git, opt.before), load(opt.git, opt.after)), indent=2))


if __name__ == "__main__":
    main()
