#!/usr/bin/env python3
"""Check the workshop without network calls, installs, or changes to checked-in files."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit

HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[1]


def check_links(markdown):
    """Check the plain Markdown links used in the workshop index (not web links)."""
    links = re.findall(r"\]\(([^)\s]+)\)", markdown.read_text(encoding="utf-8"))
    bad, n = [], 0
    for link in links:
        url = urlsplit(link)
        if url.scheme or url.netloc or not url.path:
            continue
        n += 1
        p = (markdown.parent / unquote(url.path)).resolve()
        if not p.is_relative_to(ROOT):
            bad.append(f"outside checkout: {link}")
        elif not p.exists():
            bad.append(f"missing: {link}")
    if bad:
        raise ValueError("; ".join(bad))
    return n


def run(cwd, program, *args):
    return subprocess.run([str(program),*map(str,args)], cwd=cwd, check=True)


def python(cwd,*args):
    return run(cwd,sys.executable,"-B",*args)


def match(actual, expected):
    if actual.read_bytes() != expected.read_bytes():
        raise ValueError(f"rebuild differs from {expected.name}")
    print("Reproduced:", expected.name, flush=True)


def check_rebuilds(tmp):
    plan = [
        (HOME, "room-tone.svg", ("room_tone.py", "{output}")),
        (HOME/"puff-pipes", "paper-bellows.svg", ("print_puzzle.py", "{output}")),
        (HOME/"concordance", "open-chat-sample.svg",
         ("plot_concordance.py", "open-chat-sample-counts.json", "fourse", "{output}")),
    ]
    for cwd, name, args in plan:
        out = tmp/name
        python(cwd, *(str(out) if a == "{output}" else a for a in args))
        match(out,cwd/name)
    music = HOME/"awkward-countdown"
    python(music,"render.py",tmp)
    match(tmp/"awkward-countdown.mid",music/"awkward-countdown.mid")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--require-node", action="store_true",
                   help="treat a missing Node executable as a failed check")
    a = p.parse_args()
    try:
        n = check_links(HOME/"README.md")
        print(f"Index links: {n} local targets found.", flush=True)
        for name in (".", "pybot2", "concordance", "puff-pipes"):
            print(f"Python tests: {name}",flush=True)
            python(HOME/name,"-m","unittest","-q")
        node = shutil.which("node")
        if node:
            run(HOME/"puff-pipes", node, "test_play.cjs")
        elif a.require_node:
            raise ValueError("Node is required for the touch-board script check.")
        else:
            print("SKIPPED: touch-board script check (Node is not installed).")
        with tempfile.TemporaryDirectory(prefix="check-workshop-") as tmp:
            check_rebuilds(Path(tmp))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        p.exit(1, f"Workshop check failed: {exc}\n")
    print("Workshop check passed. MP4, MP3, and PDF are not rebuilt by this command.")


if __name__ == "__main__":
    main()
