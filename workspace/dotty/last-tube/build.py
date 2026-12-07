"""Build the single-file returns desk from the four Markdown scenes."""
from html import escape
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ICONS = {
    "spoon": '<path d="M31 21 17 45q-4 6-7 3t1-8l16-23" fill="#a9b7b0" stroke="#455451" stroke-width="2"/><ellipse cx="36" cy="17" rx="9" ry="13" transform="rotate(32 36 17)" fill="#dce2dc" stroke="#455451" stroke-width="2"/><path d="M37 10q-6 1-7 7" fill="none" stroke="#fff" stroke-width="2"/>',
    "tile": '<path d="m13 11 33 3 3 35-36-3-4-29Z" fill="#1b4462"/><path d="m10 8 35 3 1 33-36-3 1-19-4-4Z" fill="#509bc1" stroke="#203a48" stroke-width="2"/><path d="m15 13 26 2v5l-26-2Z" fill="#94c6d4"/><path d="m7 18 4 4 5-2-3-5Z" fill="#ead4a6"/>',
    "key": '<path d="m31 25-15 20-7 1-2-4 5-3 2-6 6-3 7-9" fill="#a57337" stroke="#633a1b" stroke-width="2"/><circle cx="36" cy="17" r="13" fill="#d6a252" stroke="#633a1b" stroke-width="2"/><ellipse cx="36" cy="17" rx="3.5" ry="5.5" fill="none" stroke="#633a1b" stroke-width="2"/>',
}
CAPSULE = ('<svg aria-hidden="true" viewBox="0 0 64 22"><rect x="3" y="4" width="58" height="14"'
           ' rx="7" fill="#c78c42" stroke="#ffe0a2"/><path d="M16 4v14m32-14v14M22 8h19"'
           ' stroke="#4a2a1a" stroke-width="2"/></svg>')
CSS_STAMP = {"desk": "11:58 PM", "spoon": "RETURNED", "tile": "RETURNED", "key": "RETURNED"}


def inline(text):
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escape(text))


def paragraphs(source):
    blocks = source.split("\n---\n", 1)[0].strip().split("\n\n")
    title = blocks.pop(0).removeprefix("# ")
    body = []
    for block in blocks:
        if block.startswith(("- [", "[")):
            continue
        if block.startswith("> "):
            tag, text = "blockquote", " ".join(line.removeprefix("> ") for line in block.splitlines())
        else:
            tag, text = "p", " ".join(block.splitlines())
        body.append(f'<{tag} class="story">{inline(text)}</{tag}>')
    return inline(title), "\n".join(body)


def scene(name):
    source = (HERE / ("README.md" if name == "desk" else f"{name}.md")).read_text()
    title, body = paragraphs(source)
    strip = f'<div class="strip"><span>PNEUMATIC RETURNS</span>{CAPSULE}<span>{CSS_STAMP[name]}</span></div>'
    if name == "desk":
        choices = re.findall(r"^- \[([^\]]+)\]\((\w+)\.md\)$", source, re.M)
        drawer = ['<section class="drawer" aria-labelledby="drawer"><h2 id="drawer">CHOOSE ONE OBJECT</h2><ul>']
        for label, key in choices:
            icon = f'<svg aria-hidden="true" viewBox="0 0 56 56">{ICONS[key]}</svg>'
            drawer.append(f'<li><a class="choice" href="#{key}">{icon}<span>{escape(label)}</span></a></li>')
        drawer.append("</ul></section>")
        action, attrs = "\n".join(drawer), ""
    else:
        action, attrs = '<a class="back" href="#desk">Back to the drawer</a>', ' class="ending"'
    return (f'<article id="{name}"{attrs} aria-labelledby="{name}-title" tabindex="-1">\n{strip}\n'
            f'<h1 id="{name}-title">{title}</h1>\n{body}\n{action}\n</article>')


def build():
    return (HERE / "desk.html.in").read_text().replace(
        "@@SCENES@@", "\n".join(scene(key) for key in (*ICONS, "desk"))
    )


if __name__ == "__main__":
    output = Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / "desk.html"
    output.write_text(build(), encoding="utf-8")
