from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parent
source = (root / "unfold.html").read_text(encoding="utf-8")
svg = re.search(r"<svg\b.*?</svg>", source, re.S).group()
poses = [
    ("Folded", "The gold wings are hidden.", 0, "0.000", "0.07 0.35", 181, "1", "0.16", 48),
    ("Covers open", "Only the green covers have moved.", 62, "0.000", "0.07 0.35", 181, "1", "0.16", 48),
    ("Wings spread", "The gold pleats spread beneath the covers.", 62, "1.000", "1 1", 181, "1", "0.16", 48),
    ("In flight", "The beetle rises; the shadow stays on the ruled board.", 62, "1.000", "1 1", 156, "1.1", "0.07", 60),
]

def set_attrs(svg, name, **attrs):
    def update(match):
        tag = match.group()
        for key, value in attrs.items():
            tag = re.sub(fr' {key}="[^"]*"', '', tag)
            tag = tag[: -2] + f' {key}="{value}"/>' if tag.endswith('/>') else tag[:-1] + f' {key}="{value}">'
        return tag
    result, count = re.subn(fr'<[^<>]+\bid="{name}"[^<>]*>', update, svg)
    assert count == 1, (name, count)
    return result

def render(number, pose):
    name, desc, angle, opacity, spread, y, zoom, shade, radius = pose
    frame = svg
    for side, direction in (("left", 1), ("right", -1)):
        frame = set_attrs(frame, side + "Cover", transform=f"rotate({angle*direction})")
        frame = set_attrs(frame, side + "Fan", opacity=opacity, transform=f"scale({spread})")
    frame = set_attrs(frame, "body", transform=f"translate(270 {y}) scale({zoom})")
    frame = set_attrs(frame, "shadow", opacity=shade, rx=radius)
    frame = re.sub(r'(<title id="svgTitle">).*?(</title>)', lambda m: m[1]+name+m[2], frame)
    frame = re.sub(r'(<desc id="svgDesc">).*?(</desc>)', lambda m: m[1]+desc+m[2], frame)
    prefix = f"p{number}-"
    ids = re.findall(r'\bid="([^"]+)"', frame)
    assert len(set(ids)) == len(ids)
    frame = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{prefix}{m[1]}"', frame)
    frame = re.sub(r'((?:href="|url\()#)([\w-]+)', lambda m: m[1]+prefix+m[2], frame)
    frame = frame.replace('aria-labelledby="svgTitle svgDesc"', f'aria-labelledby="{prefix}svgTitle {prefix}svgDesc"')
    assert all(ref in {prefix+i for i in ids} for ref in re.findall(r'(?:href="|url\()#([\w-]+)',frame))
    return f"<figure>{frame}<figcaption><b>{number:02d} · {name}</b><br>{desc}</figcaption></figure>"

header = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Four Poses of a Paper Beetle</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#112a2a;color:#f7e8c8;font:16px/1.45 system-ui,sans-serif}main{max-width:1040px;margin:auto;padding:clamp(14px,4vw,32px)}header small{letter-spacing:.16em;text-transform:uppercase;color:#ffd479}h1{font:clamp(28px,6vw,48px)/1.1 Georgia,serif;margin:.25em 0}p{margin:.5em 0 1.3em;color:#ded5be}.panels{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}figure{margin:0;border:1px solid #57736a;border-radius:9px;overflow:hidden}svg{width:100%;height:auto;display:block}figcaption{padding:8px 12px}figcaption b{color:#ffd479}footer{margin-top:1em}a{color:#ffd479}a:focus-visible{outline:2px solid white;outline-offset:4px}@media(max-width:520px){.panels{grid-template-columns:1fr}}
</style>
<main><header><small>Paper mechanics · Companion plate</small><h1>Four Poses of a Paper Beetle</h1><p>Read left to right across each row. The ruled board and its center mark stay fixed.</p></header><div class="panels">
"""
page = header + "\n".join(render(n, pose) for n, pose in enumerate(poses, 1)) + '\n</div><footer><a href="unfold.html">Open the animated plate</a></footer></main></html>\n'
out = root / "poses.html"
if sys.argv[1:] == ["--check"]:
    if out.read_text(encoding="utf-8") != page:
        raise SystemExit("poses.html is stale")
else:
    out.write_text(page, encoding="utf-8")
