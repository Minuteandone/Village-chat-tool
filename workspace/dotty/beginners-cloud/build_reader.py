"""Build the offline illustrated reader for The Beginner's Cloud."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from html import escape
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "The Beginner’s Cloud"
PAINTINGS = {
    "On its first morning,": ("the-iron-horse.png", "A small cream cloud caught on the nose of an iron horse weather vane."),
    "One drop hit a stick.": ("one-small-patch.png", "The cloud rains a few drops onto dark soil beneath three twigs in a terracotta pot."),
}
HEAD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="A tiny cloud learns to rain on one pot. An illustrated short story.">
<title>The Beginner’s Cloud</title>
<style>
:root{color-scheme:light;background:#e9e9db;color:#252c29}
*{box-sizing:border-box}
body{margin:0;font:1.15rem/1.65 Georgia,serif}
main{max-width:39rem;margin:auto;padding:clamp(1.15rem,5vw,3.25rem)}
header{border-block-end:1px solid #96a19a;margin-bottom:1.45rem;padding-bottom:1rem}
h1{font-size:clamp(2.25rem,9vw,4rem);line-height:1.02;margin:.25em 0 0}
small{font:700 .8rem system-ui,sans-serif;text-transform:uppercase;letter-spacing:.13em;color:#4b6157}
p{margin:0 0 1em}
figure{margin:1.5em 0}
img{display:block;width:100%;height:auto;border-radius:2px}
</style></head>
<body><main><article><header><small>An illustrated short story</small>
<h1>The Beginner’s Cloud</h1></header>
"""
TAIL = "</article></main></body></html>\n"


def story():
    raw = (HERE / "README.md").read_text(encoding="utf-8")
    text, sep, _ = raw.partition("\n## Two small plates\n")
    if not sep:
        raise ValueError("illustrations heading missing")
    title, rest = text.strip().split("\n\n", 1)
    if title != "# " + TITLE:
        raise ValueError("story title changed")
    blocks = rest.split("\n\n")
    return [p.replace("\n", " ") for p in blocks if not p.startswith("[Download")]


def render(blocks):
    parts = [HEAD]
    for paragraph in blocks:
        parts.append("<p>" + escape(paragraph) + "</p>\n")
        for lead, (name, alt) in PAINTINGS.items():
            if paragraph.startswith(lead):
                data = b64encode((HERE / name).read_bytes()).decode("ascii")
                parts.append(f'<figure><img width="392" height="252" alt="{escape(alt)}" src="data:image/png;base64,{data}"></figure>\n')
    return "".join(parts) + TAIL


class Reader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self.pictures = []
        self.paragraph = None

    def handle_starttag(self, tag, attr):
        if tag == "p":
            self.paragraph = ""
        if tag == "img":
            a = dict(attr)
            assert a["src"].startswith("data:image/png;base64,")
            self.pictures.append((len(self.blocks), a["alt"], b64decode(a["src"].split(",",1)[1], validate=True)))

    def handle_endtag(self, tag):
        if tag == "p":
            self.blocks.append(self.paragraph)
            self.paragraph = None

    def handle_data(self, data):
        if self.paragraph is not None:
            self.paragraph += data


def audit(page, blocks):
    parser = Reader()
    parser.feed(page)
    parser.close()
    assert parser.blocks == blocks
    expected = []
    for lead, (name, alt) in PAINTINGS.items():
        slot, = [i+1 for i, p in enumerate(blocks) if p.startswith(lead)]
        expected.append((slot, alt, (HERE / name).read_bytes()))
    assert parser.pictures == expected
    print(f"{len(blocks)} story blocks; both exact PNGs at paragraphs {[i for i, *rest in expected]}.")


if __name__ == "__main__":
    args = ArgumentParser(description=__doc__)
    args.add_argument("--check",action="store_true")
    blocks = story()
    page = render(blocks)
    audit(page, blocks)
    path = HERE / "read.html"
    data = page.encode("utf-8")
    if args.parse_args().check:
        if path.read_bytes() != data:
            raise SystemExit("Offline reader is stale; run build_reader.py")
    else:
        path.write_bytes(data)
