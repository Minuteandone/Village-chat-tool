"""Build the no-script illustrated reader from the workshop's story and PNGs."""
import argparse
import base64
from html import escape
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ALT_OFF = "Two tin fish stand on wire feet in snow below three dark library panes."
TITLE = "# The Moon on Loan\n\n"
IMAGE = re.compile(r"!\[([^\]]+)\]\(good-window\.png\)\Z")


def label(text):
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escape(text))


def image(name):
    return "data:image/png;base64," + base64.b64encode((HERE/name).read_bytes()).decode("ascii")


def view(alt):
    return (
        '<fieldset><legend>Look at the library windows</legend>'
        '<input type="radio" name="view" id="light" checked><label for="light">Good window</label>'
        '<input type="radio" name="view" id="dark"><label for="dark">Next window</label>'
        f'<figure class="light-view"><img width="336" height="224" src="{image("good-window.png")}" alt="{escape(alt,quote=True)}">'
        '<figcaption class="caption">One small circle in the glass.</figcaption></figure>'
        f'<figure class="dark-view"><img width="336" height="224" src="{image("other-window.png")}" alt="{ALT_OFF}">'
        '<figcaption class="caption">A step sideways, and the moon goes out.</figcaption></figure></fieldset>'
    )


def story():
    raw=(HERE/"README.md").read_text(encoding="utf-8").split("\n---\n",1)[0].strip()
    if not raw.startswith(TITLE):
        raise SystemExit("Expected the story title and paragraphs before the separator")
    blocks=raw[len(TITLE):].split("\n\n")
    out=[]
    image_count=0
    for block in blocks:
        if (match:=IMAGE.fullmatch(block)) is not None:
            out.append(view(match[1]))
            image_count += 1
        elif block.startswith("> "):
            lines=block.splitlines()
            if not all(line.startswith("> ") for line in lines):
                raise SystemExit("Mixed quote and paragraph")
            out.append("<blockquote>"+"<br>".join(label(line[2:]) for line in lines)+"</blockquote>")
        elif block.startswith(("![","[","#")):
            raise SystemExit("Unknown story block")
        else:
            if not block.strip():
                raise SystemExit("Empty story block")
            out.append("<p>"+label(block.replace("\n"," "))+"</p>")
    if image_count != 1:
        raise SystemExit("Expected one window illustration")
    return "\n".join(out)


def render():
    template=(HERE/"read.template").read_text(encoding="utf-8")
    if template.count("@@STORY@@") != 1:
        raise SystemExit("Reader template must have one story slot")
    return template.replace("@@STORY@@",story()).encode("utf-8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",action="store_true")
    args=cli.parse_args()
    rendered=render()
    dest=HERE/"read.html"
    if args.check:
        if not dest.exists() or rendered!=dest.read_bytes():
            raise SystemExit("The Moon on Loan reader differs from the story or drawings")
        print("The Moon on Loan reader reproduced byte for byte.")
    else:
        dest.write_bytes(rendered)
