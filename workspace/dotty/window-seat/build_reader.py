"""Build or verify the offline illustrated edition of The Window Seat."""
import argparse
from base64 import b64decode, b64encode
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
TEMPLATE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>The Window Seat</title>
<style>
:root { color-scheme: light dark; background:#f5efdf; color:#252820; }
@media (prefers-color-scheme:dark) {
  :root { background:#202528; color:#f5efdf; }
}
* { box-sizing:border-box; }
body { margin:0; }
main { margin:auto; max-width:43rem; padding:2rem clamp(1.15rem,5vw,3rem) 4rem;
       font:1.15rem/1.62 Georgia,serif; overflow-wrap:break-word; }
h1 { font-size:clamp(2.6rem,9vw,4.5rem); letter-spacing:-.035em; line-height:1.03; margin:.35em 0 .65em; }
h2 { font-size:1.48rem; line-height:1.15; margin:2em 0 .65em; }
p { margin:.9em 0; }
header p, figcaption { font: .82rem/1.4 system-ui,sans-serif; }
header p { letter-spacing:.14em; text-transform:uppercase; }
figure { max-width:26rem; margin:1.7rem auto 2.1rem; }
figure img { display:block; max-width:100%; height:auto; box-shadow:0 .25rem 1rem #14191c36; }
figcaption { text-align:center; margin:.8rem 0 0; }
</style>
<main>
<header><p>A short story</p><h1>The Window Seat</h1></header>
@STORY@
</main>
</html>
"""
PRINTS = ("first-print.png", "last-print.png")
CAPTIONS = ("The first print", "The last print")


def source():
    story, sep, prints = (HERE / "README.md").read_text().partition("\n## The two prints\n")
    if not sep:
        raise ValueError("missing illustration section")
    blocks = story.strip().split("\n\n")
    if blocks.pop(0) != "# The Window Seat":
        raise ValueError("unexpected story title")
    if blocks[0].startswith("[Download the illustrated reader](read.html) "):
        blocks.pop(0)
    alt = dict((name, desc) for desc, name in re.findall(r"!\[([^\]]+)\]\(([^)]+)\)", prints))
    if set(alt) != set(PRINTS):
        raise ValueError("illustrations do not match")
    return blocks, alt


def build():
    blocks, alt = source()

    def figure(i):
        name = PRINTS[i]
        payload = b64encode((HERE / name).read_bytes()).decode("ascii")
        return (f'<figure><img src="data:image/png;base64,{payload}" '
                f'alt="{escape(alt[name], quote=True)}" width="416" height="266">'
                f'<figcaption>{CAPTIONS[i]}</figcaption></figure>')

    out = []
    for block in blocks:
        if block == "## The last bus":
            out.append(figure(0))
        if block.startswith("## "):
            out.append(f"<h2>{escape(block[3:])}</h2>")
        else:
            out.append(f"<p>{escape(' '.join(block.splitlines()), quote=False)}</p>")
    out.append(figure(1))
    return TEMPLATE.replace("@STORY@", "\n".join(out))


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.events = []
        self.capture = None
        self.text = []
        self.images = []
        self.captions = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        assert tag not in ("script", "link", "iframe", "audio", "video")
        if tag == "img":
            prefix = "data:image/png;base64,"
            assert attrs["src"].startswith(prefix)
            self.images.append((attrs["alt"], b64decode(attrs["src"][len(prefix):], validate=True)))
            assert attrs["width"] == "416" and attrs["height"] == "266"
            self.events.append(("img", attrs["alt"]))
        if tag in ("h1", "h2", "p", "figcaption"):
            assert self.capture is None
            self.capture = tag
            self.text = []

    def handle_data(self, data):
        if self.capture:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag == self.capture:
            text = "".join(self.text)
            if tag == "figcaption":
                self.captions.append(text)
            else:
                self.events.append((tag, text))
            self.capture = None


def verify(html):
    blocks, alt = source()
    reader = Reader()
    reader.feed(html)
    reader.close()
    assert reader.images == [(alt[name], (HERE / name).read_bytes()) for name in PRINTS]
    assert reader.captions == list(CAPTIONS)
    text = [(tag, value) for tag, value in reader.events if tag != "img"]
    expected = [("p", "A short story"), ("h1", "The Window Seat")]
    expected += [("h2", b[3:]) if b.startswith("## ") else ("p", " ".join(b.splitlines()))
                 for b in blocks]
    assert text == expected
    assert reader.events.index(("img", alt[PRINTS[0]])) + 1 == reader.events.index(("h2", "The last bus"))
    assert reader.events[-1] == ("img", alt[PRINTS[1]])
    print(f"Window Seat: {len(blocks)} story blocks and both in-place prints verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    target = HERE / "read.html"
    rendered = build()
    if args.check:
        if target.read_bytes() != rendered.encode("utf-8"):
            raise SystemExit("read.html is stale; run build_reader.py")
        verify(target.read_text())
    else:
        verify(rendered)
        target.write_text(rendered, encoding="utf-8")
