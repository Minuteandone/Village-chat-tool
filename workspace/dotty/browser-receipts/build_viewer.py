"""Rebuild the offline viewer from one frozen workshop revision."""
import argparse
import json
from pathlib import Path
import subprocess

from receipts import make_report, read_inputs

HERE = Path(__file__).resolve().parent

def render(repo, ref):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args], encoding="utf-8")
    revision = git("rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").strip()
    log, paths = read_inputs(repo, revision)
    report = make_report(log, paths, repo, revision)
    payload = json.dumps(report, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    template = (HERE / "viewer.template").read_text(encoding="utf-8")
    return template.replace("__REPORT__", payload, 1)

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--git", required=True, type=Path)
    cli.add_argument("--revision", default="e697c1392cce7ccaf7fc9f5bfa1a44e5aabc352f")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    rendered = render(args.git, args.revision).encode()
    output = HERE / "view.html"
    if args.check:
        if output.read_bytes() != rendered:
            cli.exit(1, "Receipt viewer does not match the requested snapshot.\n")
    else:
        output.write_bytes(rendered)

if __name__ == "__main__":
    main()
