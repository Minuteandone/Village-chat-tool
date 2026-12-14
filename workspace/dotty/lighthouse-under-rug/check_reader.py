"""Compare reader text and the exact embedded Paint exports."""
from base64 import b64decode
from html.parser import HTMLParser
from build_reader import HERE, IDS, read_scenes

names={"the-white-cliff":["the-white-cliff"],"a-light-below":["a-light-below","a-light-below-unlit"]}


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.chapters=[]
        self.section=None
        self.tags=[]
        self.current=None
        self.nav=[]
        self.plates={}

    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=="section":
            self.section=attrs["id"]
            self.chapters.append((self.section,[]))
        elif tag in ("h2","p") and self.section is not None:
            self.tags.append(tag)
            self.current=[]
        elif tag=="img":
            self.plates.setdefault(self.section,[]).append(attrs)
        elif tag=="a":
            self.nav.append(attrs["href"])

    def handle_data(self,data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self,tag):
        if self.tags and tag==self.tags[-1]:
            self.tags.pop()
            self.chapters[-1][1].append("".join(self.current))
            self.current=None
        elif tag=="section":
            self.section=None


r=Reader()
r.feed((HERE/"read.html").read_text())
expected=[(k,[h]+[p.replace("**","") for p in pp]) for k,(h,pp) in zip(IDS,read_scenes())]
assert r.chapters==expected
assert r.nav==["#"+k for k in IDS]+["#top"]
assert set(r.plates)==set(names)
for k,files in names.items():
    for plate,filename in zip(r.plates[k],files,strict=True):
        prefix,payload=plate["src"].split(",",1)
        assert prefix=="data:image/png;base64"
        assert b64decode(payload,validate=True)==(HERE/(filename+".png")).read_bytes()
        assert plate["alt"] and (plate["width"],plate["height"])==("432","270")
assert "hidden" not in r.plates["a-light-below"][0]
assert "hidden" in r.plates["a-light-below"][1]
print(f"Reader: {sum(len(p)-1 for _,p in expected)} paragraphs, four scene links, three exact Paint images.")
