"""Check the distributed HTML itself, independent of the reader builder."""
from base64 import b64decode
from html.parser import HTMLParser
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.capture=None
        self.texts=[]
        self.images=[]
        self.plate=None

    def handle_starttag(self,tag,attributes):
        a=dict(attributes)
        if tag in ("script","iframe","link","video","audio"):
            raise AssertionError(f"Unexpected dependent content: {tag}")
        if tag in ("p","li"):
            self.capture=[]
        if tag=="figure":
            self.plate=a["data-plate"]
        if tag=="img":
            assert self.plate is not None and a["alt"]
            assert a["src"].startswith("data:image/png;base64,")
            assert a["width"]=="320" and a["height"]=="200"
            assert b64decode(a["src"].split(",",1)[1],validate=True)==(HERE/self.plate).read_bytes()
            self.images.append((self.plate,self.texts[-1]))

    def handle_data(self,data):
        if self.capture is not None:
            self.capture.append(data)

    def handle_endtag(self,tag):
        if tag in ("p","li"):
            self.texts.append("".join(self.capture))
            self.capture=None
        if tag=="figure":
            self.plate=None


def main():
    p=Reader()
    p.feed((HERE/"read.html").read_text(encoding="utf-8"))
    expected=[]
    raw=(HERE/"README.md").read_text(encoding="utf-8").split("\n## From the curb",1)[0].split("\n\n",1)[1]
    for block in raw.strip().replace("**","").split("\n\n"):
        if block.startswith("1. "):
            expected.extend(" ".join(item.split()) for item in re.split(r"(?m)^\d+\. ",block)[1:])
        else:
            expected.append(" ".join(block.split()))
    assert p.texts==expected
    assert [name for name,_ in p.images]==["o-and-a.png","q-and-a.png","other-only.png"]
    assert [t for _,t in p.images]==[
        "“You can have O & A,” she said.",
        "She bought a connector from the radio shop and hooked up the stray light. The O grew a tail. From the ticket window it looked like a perfectly ordinary Q. From the pavement underneath, the tail hung rather low, like a shoe somebody had put out to dry.",
        "That night Rita put up Q & A by turning on two switches. When she turned off MARQUEE, she forgot OTHER.",
    ]
    assert p.texts[-1].endswith("ran the last bit again.")
    print(f"All {len(p.texts)} story blocks and all three embedded images verified in order")


if __name__=="__main__":
    main()
