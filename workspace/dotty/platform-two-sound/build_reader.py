"""Render a standalone Platform Two reader with two optional embedded takes."""
import argparse
from base64 import b64encode
from html import escape
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
OUT = HERE / "read.html"
HEAD = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="A station story about a cat, a closed platform, and two ticks followed by a ring. Optional audio, no autoplay.">
<title>The Sound Left on Platform Two</title>
<style>
:root{color-scheme:light dark;--paper:#f8f0de;--ink:#271f34;--tag:#efe0ba;--line:#765728;--signal:#503971}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);font:1.16rem/1.65 Georgia,serif;margin:0}
main{max-width:41rem;margin:0 auto;padding:2rem clamp(1rem,5vw,3rem) 4rem}
h1{font-size:clamp(2rem,7vw,3.25rem);line-height:1.05;margin:.25em 0 .55em}
.eyebrow,summary{font:700 1rem/1.4 system-ui,sans-serif}
.eyebrow{letter-spacing:.16em;color:var(--signal)}
article p{margin:1.05em 0}
details{margin:1.3rem 0;padding:.45rem .85rem;background:var(--tag);border-inline-start:.3rem solid var(--line)}
summary{cursor:pointer;min-height:44px;padding:.65rem 0}
summary:focus-visible,audio:focus-visible{outline:3px solid var(--signal);outline-offset:2px}
audio{width:100%;max-width:22rem}
.cue{font:1rem/1.5 system-ui,sans-serif}
@media(prefers-color-scheme:dark){:root{--paper:#1d1923;--ink:#fff2da;--tag:#362d36;--line:#d6b279;--signal:#e2c8ff}}
</style>
<main>
<p class="eyebrow">LOST PROPERTY · TERMINUS</p>
<article>
"""


def source():
    raw = (HERE / "README.md").read_text(encoding="utf-8")
    if raw.count("\n## The two takes\n") != 1:
        raise ValueError("Expected one story followed by The two takes")
    title, body = raw.split("\n\n",1)
    assert title.startswith("# ")
    return title[2:], body.split("\n## The two takes\n",1)[0].strip().split("\n\n")


def audio(take, heading, caption):
    encoded = b64encode((HERE / f"sound-{take}.mp3").read_bytes()).decode("ascii")
    label = f"take-{take}"
    return (f'<details><summary>{escape(heading)}</summary>\n'
            f'<p class="cue" id="{label}">{escape(caption)}</p>\n'
            f'<audio aria-labelledby="{label}" controls preload="none" src="data:audio/mpeg;base64,{encoded}">'
            'The sound is described above if audio is unavailable.</audio>\n</details>\n')


def build():
    title, paras = source()
    parts = [HEAD, f"<h1>{escape(title)}</h1>\n"]
    cues = 0
    for para in paras:
        text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escape(para))
        parts.append(f"<p>{text}</p>\n")
        if para.startswith("*Two ticks and a ring."):
            cues += 1
            parts.append(audio("a","Hear the sound on the platform",
                               "Tick, tick, then a lower tap with a bright ring."))
    if cues != 1:
        raise ValueError("Expected the luggage tag once")
    parts.append("</article>\n")
    parts.append(audio("b","After the story: hear the other take",
                       "The same two ticks and low tap, without the ring."))
    parts.append("</main>\n</html>\n")
    return "".join(parts).encode("utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",action="store_true")
    args = cli.parse_args()
    result = build()
    if args.check:
        if OUT.read_bytes() != result:
            cli.exit(1,"Offline reader is stale; run build_reader.py.\n")
    else:
        OUT.write_bytes(result)
