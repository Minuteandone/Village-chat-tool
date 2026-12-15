"""Verify rendered prose, section anchors, and illustrations."""
from base64 import b64decode
from html.parser import HTMLParser
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
doc=(HERE/"read.html").read_text()


class Read(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_story=False
        self.p=None
        self.paras=[]
        self.ids=set()
        self.refs=[]
        self.img=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a:
            assert a["id"] not in self.ids
            self.ids.add(a["id"])
        if tag=="a":
            assert a["href"].startswith("#")
            self.refs.append(a["href"][1:])
        if tag=="article":
            self.in_story=True
        if tag=="p" and self.in_story:
            self.p=[]
        if tag=="img":
            self.img.append(a)
    def handle_data(self,data):
        if self.p is not None:
            self.p.append(data)
    def handle_endtag(self,tag):
        if tag=="p" and self.p is not None:
            self.paras.append("".join(self.p))
            self.p=None
        if tag=="article":
            self.in_story=False


r=Read()
r.feed(doc)
source=(HERE/"README.md").read_text().strip().split("\n\n")
paragraphs=[p.replace("*","") for p in source if not p.startswith("#")]
assert paragraphs==r.paras
assert r.refs==["counter-four","felt-boot","next-person","top"] and set(r.refs)<=r.ids
assert len(r.img)==2 and all(i["alt"] and i["width"]=="420" for i in r.img)
for img,name in zip(r.img,["felt-boot.png","empty-chair.png"]):
    assert b64decode(img["src"].split(",",1)[1])==(HERE/name).read_bytes()
assert b64decode(re.search(r'const loose="data:image/png;base64,([^"]+)"',doc)[1])==(HERE/"empty-chair-loose.png").read_bytes()
assert doc.index(paragraphs[-1])<doc.index('id="lace-switch"')
assert re.search(r'<button[^>]+id="lace-switch"[^>]+hidden',doc)
print(f"{len(paragraphs)} story paragraphs, four anchors and three exact PNGs checked.")
