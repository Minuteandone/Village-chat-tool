"""Verify offline contents and the in-story placement of the postcard reveal."""
import base64
from html.parser import HTMLParser
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paragraphs = []
        self.images = []
        self.reveals = []
        self.summaries = 0
        self.images_per_reveal = []
        self.detail = False
        self.paragraph = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        assert tag not in {"script", "iframe", "audio", "video", "object", "link"}
        assert "href" not in attrs and "srcset" not in attrs and not any(k.startswith("on") for k in attrs)
        assert "src" not in attrs or tag == "img"
        if tag == "p":
            assert self.paragraph is None and not self.detail
            self.paragraph = []
        if tag == "details":
            assert "open" not in attrs and not self.detail and self.paragraph is None
            self.detail = True
            self.reveals.append(len(self.paragraphs))
            self.images_per_reveal.append(0)
        if tag == "summary":
            assert self.detail
            self.summaries += 1
        if tag == "img":
            assert self.detail and attrs.get("alt", "").strip()
            self.images_per_reveal[-1] += 1
            assert (attrs["width"], attrs["height"]) == ("352", "224")
            prefix = "data:image/png;base64,"
            assert attrs["src"].startswith(prefix)
            self.images.append(base64.b64decode(attrs["src"][len(prefix):], validate=True))

    def handle_endtag(self, tag):
        if tag == "p":
            self.paragraphs.append("".join(self.paragraph))
            self.paragraph = None
        if tag == "details":
            self.detail = False

    def handle_data(self, data):
        if self.paragraph is not None:
            self.paragraph.append(data)


source = (HERE / "second-label.md").read_text(encoding="utf-8").split("\n---\n", 1)[0]
paragraphs = source.strip().split("\n\n")[1:]
reader = Reader()
reader.feed(Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "read.html").read_text(encoding="utf-8"))
reader.close()
assert reader.paragraphs == [p.replace("**", "") for p in paragraphs]
assert len(reader.reveals) == reader.summaries == 2
assert reader.images_per_reveal == [2, 1]
assert reader.reveals[1] == len(paragraphs)
assert "Half the cards had frogs." in paragraphs[reader.reveals[0] - 1]
assert reader.images == [(HERE / name).read_bytes() for name in
                         ("postcard-frog.png", "postcard-kettle.png", "after-closing.png")]
print(f"{len(paragraphs)} story paragraphs, two postcards, and Len’s ending picture checked.")
