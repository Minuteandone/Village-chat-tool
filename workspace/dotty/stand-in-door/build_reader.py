"""Build and check one offline file with both views of the stage door."""
import argparse
from base64 import b64decode, b64encode
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
TITLE="The Door That Had to Be Held"
VIEWS=(
    ("from-the-seats.png","What the audience sees"),
    ("from-the-wing.png","What the stagehand sees"),
)
TEMPLATE="""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark light">
<title>The Door That Had to Be Held</title>
<style>
:root{color-scheme:dark;background:#27221f;color:#f4e6d0}
body{margin:0}
main{margin:auto;max-width:40rem;padding:1.6rem clamp(1rem,5vw,2.8rem) 4rem;font:1.18rem/1.62 Georgia,serif}
header{border-top:1px solid #9e795d;padding-top:1rem}
header p,figcaption{font:.82rem/1.4 system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:#e6b495}
h1{font-size:clamp(2.35rem,9vw,4.5rem);letter-spacing:-.035em;line-height:1;margin:.24em 0 .65em}
h2{font-size:1.52rem;margin:1.7em 0 .5em;line-height:1.2}
p{margin:.9em 0;overflow-wrap:break-word}
figure{margin:1.45rem auto 1.85rem;max-width:28rem}
figure img{display:block;width:100%;height:auto;border:1px solid #795e48;box-sizing:border-box}
figcaption{margin:.55rem 0;text-align:left}
@media(prefers-color-scheme:light){
  :root{color-scheme:light;background:#fbf0dd;color:#2e2520}
  header p,figcaption{color:#784635}
}
</style>
<main>
<header><p>From the wings</p><h1>The Door That Had to Be Held</h1></header>
<article aria-label="Story">
@STORY@
</article>
</main>
</html>
"""


def source():
    before, sep, illustrations=(HERE/"README.md").read_text().partition("\n## Two views of the set\n")
    if not sep:
        raise ValueError("missing illustration section")
    blocks=before.strip().split("\n\n")
    assert blocks.pop(0)=="# "+TITLE
    if blocks[0].startswith("[Open the offline illustrated reader](read.html)"):
        blocks.pop(0)
    alt={name:desc for desc,name in re.findall(r"!\[([^\]]+)\]\(([^)]+)\)",illustrations)}
    assert set(alt)=={name for name,_ in VIEWS}
    return blocks,alt


def content(blocks):
    for block in blocks:
        if block.startswith("## "):
            yield "h2",block[3:]
        else:
            yield "p"," ".join(block.splitlines())


def build():
    blocks,alt=source()

    def picture(i):
        filename,caption=VIEWS[i]
        data=b64encode((HERE/filename).read_bytes()).decode("ascii")
        return (f'<figure><img src="data:image/png;base64,{data}" '
                f'width="432" height="276" alt="{escape(alt[filename],quote=True)}">'
                f'<figcaption>{escape(caption)}</figcaption></figure>')

    lines=[picture(0)]
    for tag,text in content(blocks):
        lines.append(f"<{tag}>{escape(text,quote=False)}</{tag}>")
        if tag=="p" and text.startswith("I held the door at the hinge edge"):
            lines.append(picture(1))
    return TEMPLATE.replace("@STORY@","\n".join(lines))


class Record(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_story=False
        self.capture=None
        self.text=[]
        self.events=[]
        self.images=[]

    def handle_starttag(self,tag,attrs):
        assert tag not in {"script","audio","iframe","link","video"}
        if tag=="article":
            self.in_story=True
        if not self.in_story:
            return
        if tag in {"p","h2","figcaption"}:
            assert self.capture is None
            self.capture=tag
            self.text=[]
        if tag=="img":
            a=dict(attrs)
            prefix="data:image/png;base64,"
            assert a["src"].startswith(prefix)
            assert (a["width"],a["height"])==("432","276")
            self.images.append((a["alt"],b64decode(a["src"][len(prefix):],validate=True)))
            self.events.append(("img",a["alt"]))

    def handle_data(self,value):
        if self.capture is not None:
            self.text.append(value)

    def handle_endtag(self,tag):
        if tag==self.capture:
            self.events.append((tag,"".join(self.text)))
            self.capture=None
        if tag=="article":
            self.in_story=False


def validate(html):
    blocks,alt=source()
    reader=Record()
    reader.feed(html)
    reader.close()
    expected=list(content(blocks))
    assert [(tag,text) for tag,text in reader.events if tag in {"h2","p"}]==expected
    assert reader.images==[(alt[name],(HERE/name).read_bytes()) for name,_ in VIEWS]
    assert [text for tag,text in reader.events if tag=="figcaption"]==[label for _,label in VIEWS]
    assert reader.events[0]==("img",alt[VIEWS[0][0]])
    index=reader.events.index(("img",alt[VIEWS[1][0]]))
    assert reader.events[index-1][1].startswith("I held the door at the hinge edge")
    assert reader.events[index+2][1].startswith("We came to the three knocks.")
    print(f"Stage door: {len(expected)} story blocks, both embedded PNGs and their positions verified.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    file=HERE/"read.html"
    result=build()
    if args.check:
        if file.read_bytes()!=result.encode("utf8"):
            raise SystemExit("read.html is stale; run build_reader.py")
        validate(file.read_text())
    else:
        validate(result)
        file.write_text(result,encoding="utf8")
