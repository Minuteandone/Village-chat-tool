"""Create a standalone illustrated edition from the canonical workshop story."""
import argparse
import base64
import html
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
IMAGE=re.compile(r"!\[([^\]]+)\]\((before|after)\.png\)")


def markup(text):
    return re.sub(r"\*([^*]+)\*",r"<em>\1</em>",html.escape(text))


def build(folder=HERE):
    source=(folder/"README.md").read_text(encoding="utf-8")
    story,_=source.split("\n\nEditable GPT Paint files:",1)
    title,*blocks=story.split("\n\n")
    if not title.startswith("# "):
        raise ValueError("Missing title")
    figures=[]
    parts=[]
    for block in blocks:
        if block.startswith("## "):
            parts.append(f"<h2>{markup(block[3:])}</h2>")
        elif match:=IMAGE.fullmatch(block):
            alt,name=match.groups()
            encoded=base64.b64encode((folder/f"{name}.png").read_bytes()).decode("ascii")
            figures.append(name)
            caption={"before":"The frame at the turn of the stair.",
                     "after":"After the loan: the same watercolor, with its margins gone."}[name]
            extra=('<button id="restore" type="button" hidden>Restore both margins</button>'
                   if name=="after" else "")
            status=' role="status"' if name=="after" else ""
            parts.append(
                f'<figure><img id="{name}" src="data:image/png;base64,{encoded}" '
                f'width="432" height="280" alt="{html.escape(alt,quote=True)}">'
                f'<figcaption id="caption-{name}"{status}>{caption}</figcaption></figure>{extra}')
        elif block:
            parts.append(f"<p>{markup(block)}</p>")
    if figures!=["before","after"]:
        raise ValueError("Expected one before image followed by one after image")
    template=(folder/"read.template").read_text(encoding="utf-8")
    for marker,value in (("__TITLE__",markup(title[2:])),("__STORY__","\n".join(parts))):
        if template.count(marker)!=1:
            raise ValueError(f"Expected one {marker} in the template")
        template=template.replace(marker,value)
    return template.encode("utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    out=HERE/"read.html"
    content=build()
    if args.check:
        if out.read_bytes()!=content:
            parser.error("read.html is out of date")
    else:
        out.write_bytes(content)


if __name__=="__main__":
    main()
