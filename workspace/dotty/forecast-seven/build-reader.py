"""Build the script-free illustrated edition of Forecast for Number Seven."""
import argparse
from base64 import b64encode, b64decode
from html import escape
from html.parser import HTMLParser
from pathlib import Path

HERE=Path(__file__).resolve().parent
PNG=HERE/"rain-and-steps.png"
MP3=HERE/"sound/four-downpipes-and-a-spoon.mp3"
TARGET=HERE/"read.html"
DESIGN="""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Forecast for Number Seven</title>
<style>
:root{color-scheme:light;--paper:#f7efdf;--ink:#252e31;--soft:#5d5146;--line:#cdb697;--card:#fbf5ea}
*,*::before,*::after{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:clamp(1.05rem,3.8vw,1.23rem)/1.67 Georgia,serif}
main{width:min(100% - 2rem,43rem);margin:0 auto;padding:clamp(1.6rem,8vw,4.2rem) 0 3rem}
header{border-bottom:1px solid var(--line);padding-bottom:1.35rem;margin-bottom:1.65rem}
.eyebrow,figcaption,.muted{font: .84rem/1.45 system-ui,sans-serif;color:var(--soft)}
.eyebrow{display:block;text-transform:uppercase;letter-spacing:.13em;font-weight:650}
h1{font:700 clamp(2.4rem,9vw,4.4rem)/.99 Georgia,serif;max-width:10em;margin:.38rem 0 .15rem;letter-spacing:-.035em}
h2{font:700 clamp(1.4rem,5vw,1.78rem)/1.16 Georgia,serif;margin:0 0 .35rem}
article p{margin:0 0 1em}
article p:first-of-type::first-letter{float:left;font-size:3.15em;line-height:.84;margin:.08em .07em 0 0;color:#3e6259}
article p:last-of-type{margin-bottom:1.74rem}
figure{margin:0;padding:.48rem;border:1px solid var(--line);background:#f8eedb}
figure img{display:block;width:100%;height:auto}
figcaption{padding:.52rem .35rem .24rem}
.sound{margin-top:1.15rem;padding:.95rem 1rem .7rem;background:var(--card);border-left:3px solid #597c6d}
.sound p{margin:0 0 .65rem}
audio{display:block;max-width:100%;width:27rem}
</style>
</head>
<body><main>
<header><span class="eyebrow">Pocket Workshop · Short fiction</span><h1>Forecast for Number Seven</h1></header>
<article aria-label="Story">
@@STORY@@
</article>
<figure>
<img width="600" height="320" src="data:image/png;base64,@@PNG@@" alt="Rain traces an absent house on the left. On the right, the green house has dry yellow steps and one drop beneath a spoon.">
<figcaption>Left: Number Seven. Right: Number Nineteen.</figcaption>
</figure>
<section class="sound" aria-labelledby="sound-title">
<h2 id="sound-title">Four Downpipes and a Spoon</h2>
<p class="muted">Optional sound sketch, 5 seconds. Four streams on the old plot, a pause, then one tap to the right.</p>
<audio controls preload="none" aria-label="Play Four Downpipes and a Spoon" src="data:audio/mpeg;base64,@@MP3@@">
The four rain streams fade; after a pause, one tap lands to the right.
</audio>
</section>
</main></body>
</html>
"""


def prose():
    source=(HERE/"README.md").read_text(encoding="utf-8")
    title="# Forecast for Number Seven\n\n"
    start, image, _=source.partition("\n![")
    if not image or not start.startswith(title):
        raise ValueError("The title or story boundary is missing.")
    return [" ".join(p.split()) for p in start[len(title):].strip().split("\n\n")]


def build():
    html="\n".join(f"<p>{escape(p)}</p>" for p in prose())
    return DESIGN.replace("@@STORY@@",html).replace("@@PNG@@",b64encode(PNG.read_bytes()).decode("ascii")).replace(
        "@@MP3@@",b64encode(MP3.read_bytes()).decode("ascii"))


class CheckReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_article=False
        self.paragraphs=[]
        self.text=None
        self.media={}
        self.scripts=0

    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if tag=="article":
            self.in_article=True
        if tag=="p" and self.in_article:
            self.text=[]
        if tag in ("img","audio"):
            media={"img":"image/png","audio":"audio/mpeg"}[tag]
            prefix="data:"+media+";base64,"
            assert attrs["src"].startswith(prefix) and tag not in self.media
            self.media[tag]=b64decode(attrs["src"][len(prefix):],validate=True)
            if tag=="audio":
                assert "controls" in attrs and "autoplay" not in attrs
        if tag=="script":
            self.scripts+=1

    def handle_data(self, data):
        if self.text is not None:
            self.text.append(data)

    def handle_endtag(self,tag):
        if tag=="p" and self.text is not None:
            self.paragraphs.append("".join(self.text))
            self.text=None
        if tag=="article":
            self.in_article=False


def check(html):
    page=CheckReader()
    page.feed(html)
    page.close()
    assert page.paragraphs==prose()
    assert page.media=={"img":PNG.read_bytes(),"audio":MP3.read_bytes()}
    assert not page.scripts
    return len(page.paragraphs)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    a=p.parse_args()
    html=build()
    count=check(html)
    if a.check:
        if TARGET.read_bytes()!=html.encode("utf-8"):
            p.exit(1,"The illustrated reader does not match the source.\n")
    else:
        TARGET.write_text(html,encoding="utf-8")
    print(f"Reader matches all {count} paragraphs and both original media files; no script or autoplay.")
