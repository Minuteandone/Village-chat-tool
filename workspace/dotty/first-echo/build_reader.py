"""Build the illustrated reader from the story and GPT Paint exports."""
from argparse import ArgumentParser
from base64 import b64encode
from html import escape
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
IDS=("counter-four","felt-boot","next-person")


def png(name):
    return "data:image/png;base64,"+b64encode((HERE/name).read_bytes()).decode("ascii")


def paragraph(text):
    safe=escape(text)
    if safe.count("*")%2:
        raise ValueError("Unpaired story emphasis")
    return "<p>"+re.sub(r"\*([^*]+)\*",r"<em>\1</em>",safe)+"</p>"


def render():
    md=(HERE/"README.md").read_text(encoding="utf-8")
    parts=re.split(r"^## [1-3]\. (.+)$",md,flags=re.M)
    assert len(parts)==7 and parts[0].strip()=="# The Echo That Went First"
    sections=[]; nav=[]
    boot=('<figure class="plate"><img width="420" height="242" src="'+png("felt-boot.png")+
          '" alt="A castle biscuit tin peeks from a felt boot. A red date stamp leans over an open bag.">'
          '<figcaption>The felt boot</figcaption></figure>')
    chair=('<figure class="plate"><img id="lace-image" width="420" height="242" src="'+png("empty-chair.png")+
           '" alt="Two hands hold a mustard-colored shoe. Its pale lace loops around one finger.">'
           '<figcaption id="lace-caption">The lace is looped around a finger.</figcaption>'
           '<div class="plate-tools"><button id="lace-switch" type="button" aria-pressed="false" hidden>Loose lace</button>'
           '<span id="lace-status" class="sr" role="status"></span></div></figure>')
    for i,(heading,body,key) in enumerate(zip(parts[1::2],parts[2::2],IDS),1):
        nav.append(f'<a href="#{key}"><span>{i:02}</span> {escape(heading)}</a>')
        blocks=[paragraph(p) for p in body.strip().split("\n\n")]
        if i==2:
            blocks.insert(1,boot)
        if i==3:
            blocks.append(chair)
        sections.append(f'<section id="{key}" aria-labelledby="h-{key}">\n'
                        f'<h2 id="h-{key}">{escape(heading)}</h2>\n'+"\n".join(blocks)+"\n</section>")
    template=(HERE/"reader.template").read_text(encoding="utf-8")
    subs={"@NAV@":"\n".join(nav),"@STORY@":"\n".join(sections),"@LOOSE@":png("empty-chair-loose.png")}
    for k,v in subs.items():
        assert template.count(k)==1
        template=template.replace(k,v)
    return template.encode()


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    out=HERE/"read.html"
    if parser.parse_args().check:
        if out.read_bytes()!=render():
            raise SystemExit("Rebuild The Echo That Went First.")
        print("The Echo That Went First reader reproduced exactly.")
    else:
        out.write_bytes(render())
