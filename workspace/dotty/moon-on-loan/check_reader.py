"""Check all story blocks, radio selectors, and embedded files independently."""
from base64 import b64decode
from html.parser import HTMLParser
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parent


class Read(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks=[]
        self.current=None
        self.inputs=[]
        self.labels=[]
        self.pictures=[]
        self.forbidden=[]
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if tag in ("h1","p","blockquote"):
            assert self.current is None
            self.current=[]
        if tag=="br" and self.current is not None:
            self.current.append("\n")
        if tag=="input":
            self.inputs.append(attrs)
        if tag=="label":
            self.labels.append(attrs.get("for"))
        if tag=="img":
            self.pictures.append(attrs)
        if tag in ("script","iframe","link","video","audio","object"):
            self.forbidden.append(tag)
    def handle_data(self,data):
        if self.current is not None:
            self.current.append(data)
    def handle_endtag(self,tag):
        if tag in ("h1","p","blockquote"):
            self.blocks.append("".join(self.current))
            self.current=None


def main():
    html=(ROOT/"read.html").read_text(encoding="utf-8")
    observed=Read()
    observed.feed(html)
    expected=[]
    md=(ROOT/"README.md").read_text(encoding="utf-8").split("\n---\n",1)[0].strip()
    for block in md.split("\n\n"):
        if block.startswith("!["):
            continue
        expected.append(re.sub(r"^# |^> ","",block,flags=re.M).replace("**",""))
    assert observed.blocks==expected
    assert [(a["type"],a["name"],a["id"],"checked" in a) for a in observed.inputs]==[
        ("radio","view","light",True),("radio","view","dark",False)]
    assert observed.labels==["light","dark"]
    assert '#light:checked~.dark-view,#dark:checked~.light-view{display:none}' in html
    assert not observed.forbidden
    assert len(observed.pictures)==2
    assert 'src=' in html and 'url(' not in html.lower()
    pr="data:image/png;base64,"
    for image,name in zip(observed.pictures,["good-window.png","other-window.png"]):
        assert image["src"].startswith(pr) and image["alt"]
        assert b64decode(image["src"][len(pr):],validate=True)==(ROOT/name).read_bytes()
    print(f"{len(expected)} exact story blocks, two exact images, mutually exclusive window controls and no external assets.")


if __name__=="__main__":
    main()
