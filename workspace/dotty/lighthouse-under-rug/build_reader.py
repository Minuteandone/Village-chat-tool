"""Build the complete offline Lighthouse reader from the text and Paint exports."""
from argparse import ArgumentParser
from base64 import b64encode
from html import escape
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
IDS=("put-it-back-dry","the-white-cliff","a-light-below","harbor-works")


def read_scenes():
    top=(HERE/"README.md").read_text().split("\n## Illustrated plates\n",1)[0]
    rows=re.split(r"^## \d\. (.+)$",top,flags=re.M)
    if len(rows)!=9 or not rows[0].startswith("# The Lighthouse"):
        raise ValueError("expected four story scenes")
    return [(rows[i],re.split(r"\n\s*\n",rows[i+1].strip())) for i in range(1,9,2)]


def inline(s):
    return re.sub(r"\*\*([^*]+)\*\*",r"<strong>\1</strong>",escape(s))


def image(name,alt,attrs=""):
    data=b64encode((HERE/(name+".png")).read_bytes()).decode("ascii")
    return f'<img width="432" height="270" src="data:image/png;base64,{data}" alt="{escape(alt)}"{attrs}>'


def two():
    return '<figure>'+image("the-white-cliff","A small boat waits under the piled rug fringe. Its ladder leans against a white baseboard.")+(
        '<figcaption class="caption">The boat under the soaked fringe.</figcaption></figure>')


def three():
    return '<figure>'+image("a-light-below","A green beam passes from a rook on its side across the boat, spoon and saucer.",' id="beam-on"')+image(
        "a-light-below-unlit","Without the green beam, the sideways rook, boat and spoon hold their positions.",' id="beam-off" hidden')+(
        '<figcaption class="caption">The light, after Bea tips the rook on its side.</figcaption>'
        '<div class="tools"><button type="button" id="lamp-control" aria-pressed="true" '
        'aria-controls="beam-on beam-off" hidden>Green beam</button>'
        '<span class="status" id="lamp-status" role="status">Beam on.</span></div></figure>')


def build():
    scenes=read_scenes()
    parts=[]
    for ident,(heading,paragraphs) in zip(IDS,scenes):
        blocks=[f"<p>{inline(p)}</p>" for p in paragraphs]
        if ident=="the-white-cliff":
            assert "A deckhand" in paragraphs[2]
            blocks.insert(3,two())
        if ident=="a-light-below":
            assert "A green bar" in paragraphs[1]
            blocks.insert(2,three())
        parts.append(f'<section id="{ident}">\n<h2>{escape(heading)}</h2>\n'+"\n".join(blocks)+"\n</section>")
    nav=" ".join(f'<a href="#{ident}">{i}. {escape(title)}</a>' for i,(ident,(title,_)) in enumerate(zip(IDS,scenes),1))
    t=(HERE/"reader.template").read_text()
    assert t.count("@@NAV@@")==t.count("@@STORY@@")==1
    return t.replace("@@NAV@@",nav).replace("@@STORY@@","\n".join(parts)).encode()


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    out=HERE/"read.html"
    result=build()
    if args.check:
        if out.read_bytes()!=result:
            raise SystemExit("Offline Lighthouse reader is stale.")
        print("Offline Lighthouse reader reproduced byte for byte.")
    else:
        out.write_bytes(result)
