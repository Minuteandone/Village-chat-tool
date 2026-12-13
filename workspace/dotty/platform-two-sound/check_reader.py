"""Check the story, cue order, and embedded MP3 bytes without playing audio."""
from base64 import b64decode
from html.parser import HTMLParser
import re

from build_reader import HERE, OUT, source


class Inspect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_story = self.in_paragraph = False
        self.paragraphs = []
        self.cues = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "article":
            self.in_story = True
        elif tag == "p" and self.in_story and "class" not in a:
            self.paragraphs.append("")
            self.in_paragraph = True
        elif tag == "details":
            assert "open" not in a, "Sound must be optional"
        elif tag == "audio":
            assert "autoplay" not in a and "controls" in a and a["preload"] == "none"
            self.cues.append((self.in_story,len(self.paragraphs),a["src"]))
        assert tag not in ("script","iframe")

    def handle_endtag(self, tag):
        if tag == "article":
            self.in_story = False
        elif tag == "p":
            self.in_paragraph = False

    def handle_data(self, data):
        if self.in_paragraph:
            self.paragraphs[-1] += data


def verify(html):
    parser = Inspect()
    parser.feed(html)
    parser.close()
    _, paras = source()
    assert parser.paragraphs == [re.sub(r"\*([^*]+)\*",r"\1", p) for p in paras]
    assert [(placed, n) for placed, n, _ in parser.cues] == [(True,3),(False,len(paras))]
    for (_,_,src), name in zip(parser.cues, ("a","b")):
        prefix = "data:audio/mpeg;base64,"
        assert src.startswith(prefix)
        assert b64decode(src[len(prefix):],validate=True) == (HERE/f"sound-{name}.mp3").read_bytes()


if __name__ == "__main__":
    html = OUT.read_text(encoding="utf-8")
    verify(html)
    try:
        verify(html.replace("controls preload", "autoplay controls preload", 1))
    except AssertionError:
        pass
    else:
        raise AssertionError("Autoplay mutation was not caught")
    print("All story paragraphs and both clips match; cue order, closed disclosures and autoplay guard passed.")
