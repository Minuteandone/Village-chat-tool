"""Embed both original MP3s and the story in the portable listening desk."""
import argparse
import base64
import html
from pathlib import Path

HERE = Path(__file__).resolve().parent


def story_blocks():
    source = (HERE/"README.md").read_text(encoding="utf-8")
    start, end = source.index("## At the slip"), source.index("## Two ways to hear it")
    blocks = source[start:end].strip().split("\n\n")
    for block in blocks:
        lines = block.splitlines()
        if lines[0].startswith("## "):
            assert len(lines) == 1
            yield "h3", lines[0][3:]
        else:
            yield "p", " ".join(lines)


def build():
    template = (HERE/"listen.template").read_text(encoding="utf-8")
    tokens = {"STORY": "\n".join(f"<{t}>{html.escape(v)}</{t}>" for t,v in story_blocks())}
    for token, name in (("BOAT","from-the-boat"),("MUSEUM","museum-speaker")):
        tokens[token] = base64.b64encode((HERE/(name+".mp3")).read_bytes()).decode("ascii")
    for key, value in tokens.items():
        marker = "@@"+key+"@@"
        assert template.count(marker) == 1
        template = template.replace(marker,value)
    return template.encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    out = HERE/"listen.html"
    expected = build()
    if args.check:
        if not out.exists() or out.read_bytes() != expected:
            raise SystemExit("Stale Last Echo Boat listener")
    else:
        out.write_bytes(expected)
