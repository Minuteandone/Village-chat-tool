"""Build a single offline HTML file from the story and its three GPT Paint plates."""
import argparse
from base64 import b64encode
from html import escape
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
STOPS=(
    ("Laundry","laundry.png","Red library magnet at the laundry. There is no fish on the map yet."),
    ("School","school.png","Red library magnet by the school playground. The paper-clip fish is at the bench."),
    ("Toward the turnaround","toward-turnaround.png","Red library magnet between the school and the turnaround. The paper-clip fish is still at the bench."),
)
PAGE="""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>You Are Here, Briefly</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#18262b;color:#f1eacf;font:1.16rem/1.66 Georgia,serif}
main{max-width:41rem;margin:auto;padding:clamp(.9rem,5vw,2.3rem)}h1,h2{line-height:1.05;color:#ffe1a1;font-weight:400}
h1{font-size:clamp(2.6rem,9vw,4.6rem);margin:.25em 0 .4em}h2{font-size:1.75rem;margin:.4em 0}
header{padding:1rem 0;border-bottom:1px solid #7a9288;margin-bottom:1.7rem}.eyebrow{font:.84rem system-ui,sans-serif;letter-spacing:.14em;color:#b6cbbb}
p{margin:0 0 1em}strong{color:#ffe1a1}#map{border-top:1px solid #7a9288;padding-top:1.4rem;margin-top:2rem}
figure{margin:1rem 0}img{display:block;width:100%;height:auto;image-rendering:pixelated;border:1px solid #7a9288}
figcaption{font:1rem/1.5 system-ui,sans-serif;color:#dbe0cf;margin-top:.7rem;min-height:3em}
.controls{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:1rem}.controls[hidden]{display:none}
button{font:1rem system-ui,sans-serif;cursor:pointer;padding:.6rem .76rem;min-height:48px;border-radius:.3rem;border:1px solid #9bb2a5;background:#283f43;color:inherit}
button[aria-pressed=true]{background:#e7c580;color:#23302d;border-color:#e7c580}
button:focus-visible{outline:3px solid #ffd28a;outline-offset:2px}
</style>
</head>
<body><main>
<header><div class="eyebrow">ROUTE 06 · A SHORT STORY</div><h1>You Are Here, Briefly</h1></header>
<article aria-label="Story">
__STORY__
</article>
<section id="map" aria-labelledby="map-title">
<h2>The map on the counter</h2>
<div class="controls" id="controls" role="group" aria-label="Position of the library magnet" hidden>
__BUTTONS__
</div>
<figure><img id="plate" width="360" height="224" src="__FIRST_IMAGE__" alt="Enamel map of Tuesday library route 06.">
<figcaption id="caption" aria-live="polite" aria-atomic="true">__FIRST_CAPTION__</figcaption></figure>
</section>
</main>
__TEMPLATES__
<script>
"use strict";
const controls=document.getElementById("controls");
const plate=document.getElementById("plate");
const caption=document.getElementById("caption");
const buttons=[...controls.querySelectorAll("button")];
const laundry=plate.getAttribute("src");
let shown=0;
buttons.forEach((button,i)=>{
 button.addEventListener("click",()=>{
  if(i===shown)return;
  const frame=document.getElementById("frame-"+i);
  plate.src=i===0?laundry:frame.content.querySelector("img").getAttribute("src");
  caption.textContent=frame.content.querySelector("p").textContent;
  buttons[shown].setAttribute("aria-pressed","false");
  button.setAttribute("aria-pressed","true");
  shown=i;
 });
});
controls.hidden=false;
</script>
</body></html>
"""


def build():
    title,story=(HERE/"README.md").read_text(encoding="utf-8").split("\n\n",1)
    assert title=="# You Are Here, Briefly"
    paragraphs=[]
    for p in story.strip().split("\n\n"):
        p=escape(" ".join(p.split()))
        p=re.sub(r"\*\*([^*]+)\*\*",r"<strong>\1</strong>",p)
        p=re.sub(r"\*([^*]+)\*",r"<em>\1</em>",p)
        paragraphs.append(f"<p>{p}</p>")
    buttons=[]
    templates=[]
    for i,(label,file,caption) in enumerate(STOPS):
        data="data:image/png;base64,"+b64encode((HERE/file).read_bytes()).decode("ascii")
        buttons.append(f'<button type="button" aria-controls="plate caption" aria-pressed="{str(i==0).lower()}">{escape(label)}</button>')
        if i==0:
            first_image=data
        templates.append(f'<template id="frame-{i}"><img src="{data}" alt=""><p>{escape(caption)}</p></template>')
    # Share the laundry bytes between the fallback image and the first button.
    templates[0]=re.sub(r'<img [^>]*>',"",templates[0])
    page=PAGE.replace('__STORY__',"\n".join(paragraphs)).replace('__BUTTONS__',"\n".join(buttons))
    page=page.replace('__TEMPLATES__',"\n".join(templates)).replace('__FIRST_IMAGE__',first_image)
    return page.replace('__FIRST_CAPTION__',escape(STOPS[0][2]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    result=build().encode("utf-8")
    target=HERE/"read.html"
    if args.check:
        if target.read_bytes()!=result:
            p.exit(1,"Rebuild You Are Here, Briefly with build_reader.py\n")
    else:
        target.write_bytes(result)
