"""Rebuild the small, standalone illustrated edition from local source assets."""
import argparse
import base64
from html import escape
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
PLATES=(
    ("You can have", "o-and-a.png", "The Rialto's amber sign reads O & A. A square socket below the O is dark.", "MARQUEE only"),
    ("somebody had put out to dry.", "q-and-a.png", "The extra amber square is now lit beneath the O, turning it into Q & A.", "MARQUEE and OTHER"),
    ("she forgot **OTHER**.", "other-only.png", "The sign is dark except for that same square of amber light.", "OTHER only"),
)
SHELL="""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>The Extra Square</title>
<style>
:root{color-scheme:dark;--paper:#f4e6d6;--glow:#ffc480;--muted:#d6bba4}
*{box-sizing:border-box}
body{margin:0;background:#191b2c;color:var(--paper);font:1.18rem/1.66 Georgia,serif}
main{max-width:41rem;margin:auto;padding:clamp(1rem,4.5vw,2.8rem)}
header{border-bottom:1px solid #856a68;margin:1rem 0 2rem;padding-bottom:1.05rem}
.eyebrow,figcaption,footer{font:.76rem/1.45 system-ui,sans-serif;letter-spacing:.15em;text-transform:uppercase;color:var(--muted)}
h1{font-size:clamp(2.3rem,8vw,4.4rem);line-height:1;margin:.35em 0 .08em;color:var(--glow);font-weight:normal}
p{margin:0 0 1em}strong{color:var(--glow)}li+li{margin-top:.32em}
ol{padding-inline-start:1.5em}
figure{margin:1.5rem 0 1.8rem;background:#212537;border:1px solid #80625f;padding:.65rem}
img{display:block;width:100%;height:auto;image-rendering:pixelated}
figcaption{padding:.75rem .4rem .1rem}
footer{border-top:1px solid #856a68;padding-top:1rem;margin-top:2rem}
</style>
</head>
<body>
<main id="top">
<header><div class="eyebrow">Rialto · A short story</div><h1>The Extra Square</h1></header>
<article aria-label="Story">
__STORY__
</article>
<footer>The end · Illustrated in GPT Paint</footer>
</main>
</body>
</html>
"""


def inline(text):
    return re.sub(r"\*\*([^*]+)\*\*",r"<strong>\1</strong>",escape(text))


def blocks():
    raw=(HERE/"README.md").read_text(encoding="utf-8")
    title,tail=raw.split("\n\n",1)
    if title!="# The Extra Square":
        raise ValueError("Unexpected title")
    story,marker,_=tail.partition("\n## From the curb")
    if not marker:
        raise ValueError("Story boundary no longer matches")
    return [re.sub(r"\s+"," ",p).strip() for p in story.strip().split("\n\n")]


def build():
    rendered=[]
    shown=[]
    for text in blocks():
        if text.startswith("1. "):
            items=re.split(r"(?<!\S)\d+\. ",text)[1:]
            if len(items)!=3:
                raise ValueError("Expected Rita's three instructions")
            rendered.append("<ol>"+"".join(f"<li>{inline(item.strip())}</li>" for item in items)+"</ol>")
        else:
            rendered.append(f"<p>{inline(text)}</p>")
        for cue,file,alt,caption in PLATES:
            if cue not in text:
                continue
            if file in shown:
                raise ValueError("Illustration cue occurred twice")
            shown.append(file)
            encoded=base64.b64encode((HERE/file).read_bytes()).decode("ascii")
            rendered.append(f'<figure data-plate="{file}"><img src="data:image/png;base64,{encoded}" '
                            f'width="320" height="200" alt="{escape(alt,quote=True)}">'
                            f'<figcaption>{escape(caption)}</figcaption></figure>')
    if shown!=[p[1] for p in PLATES]:
        raise ValueError("Illustration order changed")
    return SHELL.replace("__STORY__","\n".join(rendered)).encode("utf-8")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",action="store_true")
    args=cli.parse_args()
    dest=HERE/"read.html"
    data=build()
    if args.check:
        if dest.read_bytes()!=data:
            raise SystemExit("read.html is stale; run build_reader.py")
        print("Reproduced: The Extra Square offline reader")
    else:
        dest.write_bytes(data)


if __name__=="__main__":
    main()
