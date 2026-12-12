"""Check exact story order, disclosure semantics, and the three image bytes."""
from argparse import ArgumentParser
from base64 import b64decode
from html.parser import HTMLParser
from pathlib import Path

HOME = Path(__file__).resolve().parent


class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.current = None
        self.body = []
        self.images = []
        self.summaries = []
        self.active = False
        self.disclosed = False
        self.receipt = None
        self.disclosures = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        assert all(not key.startswith("on") for key in attributes)
        assert all(key not in attributes for key in ("href","srcset","action","poster"))
        if tag == "article":
            self.active = True
        if tag == "div" and attributes.get("class") == "receipt":
            assert self.active and self.receipt is None
            self.receipt = []
        if tag == "details":
            assert self.receipt == ["ticket"] and "open" not in attributes
            self.disclosed = True
        if tag in ("summary","blockquote","p") and self.active:
            assert self.current is None
            self.current = (tag, [])
        if tag == "img":
            assert self.disclosed and self.receipt == ["ticket","summary"]
            assert attributes["alt"] and (attributes["width"],attributes["height"]) == ("352","224")
            prefix = "data:image/png;base64,"
            data = attributes["src"]
            assert data.startswith(prefix)
            self.images.append(b64decode(data[len(prefix):],validate=True))
            self.receipt.append("image")
        else:
            assert "src" not in attributes
        self.tags.append(tag)

    def handle_data(self,data):
        if self.current:
            self.current[1].append(data)

    def handle_endtag(self,tag):
        if tag == "article":
            self.active = False
        if tag == "details":
            assert self.disclosed
            self.disclosed = False
        if self.current and self.current[0] == tag:
            txt = "".join(self.current[1])
            self.current = None
            if tag == "summary":
                assert self.disclosed and self.receipt == ["ticket"]
                self.summaries.append(txt)
                self.receipt.append("summary")
            elif tag == "blockquote":
                assert self.receipt == [] and not self.disclosed
                self.body.append("> "+txt)
                self.receipt.append("ticket")
            else:
                assert self.receipt is None
                self.body.append(txt)
        if tag == "div" and self.receipt is not None:
            self.disclosures.append(self.receipt)
            self.receipt = None


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("page",nargs="?",type=Path,default=HOME/"read.html")
    page=p.parse_args().page.read_text(encoding="utf-8")
    audit=Audit()
    audit.feed(page)
    audit.close()
    paragraphs=(HOME/"README.md").read_text(encoding="utf-8").partition("\n---\n")[0].strip().split("\n\n")[1:]
    assert audit.body == paragraphs
    assert len(paragraphs)==22 and len(audit.disclosures)==3
    assert audit.disclosures == [["ticket","summary","image"]]*3
    assert audit.summaries == [f"See {day}’s receipt in the machine" for day in ("Thursday","Friday","Monday")]
    assert audit.images == [(HOME/f).read_bytes() for f in ("one-shoe.png","one-shoe.png","no-shoe.png")]
    assert not set(audit.tags).intersection("script link iframe object embed form video audio base".split())
    assert "url(" not in page and "@import" not in page
    print("22 story blocks, three independent disclosures, and Thursday/Friday/Monday artwork matched exactly.")


if __name__=="__main__":
    main()
