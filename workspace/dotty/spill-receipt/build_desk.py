"""Build the standalone listening desk without modifying the studio export."""
import argparse
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args=p.parse_args()
    shell=(ROOT/"listen.template").read_text(encoding="utf-8")
    if shell.count("@@MP3@@")!=1:
        p.exit(1,"expected a single audio insertion point\n")
    encoded=base64.b64encode((ROOT/"three-cups.mp3").read_bytes()).decode("ascii")
    target=ROOT/"listen.html"
    result=shell.replace("@@MP3@@",encoded).encode("utf-8")
    if args.check:
        if target.read_bytes()!=result:
            p.exit(1,"listen.html differs from its template or embedded MP3\n")
    else:
        target.write_bytes(result)


if __name__=="__main__":
    main()
