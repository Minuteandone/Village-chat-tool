"""Draw and verify the two arrows redirected by the 23/24 swap."""
from math import cos, hypot, pi, sin
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

from audit import DECK, riffle

SWAP = (22, 23)
NS = "{http://www.w3.org/2000/svg}"


def move(pair=None):
    layout = riffle(DECK)
    if pair:
        a, b = pair
        layout[a], layout[b] = layout[b], layout[a]
    return {card + 1: slot for slot, card in enumerate(layout, 1)}


def orbit(start, edges):
    ring = [start]
    while edges[ring[-1]] != start:
        ring.append(edges[ring[-1]])
    return ring


def ring_svg(ring, cx, cy, radius, changed, group):
    points = [(cx + radius*sin(2*pi*i/len(ring)), cy - radius*cos(2*pi*i/len(ring)))
              for i in range(len(ring))]
    pieces = [f'<g id="{group}">']
    for i, slot in enumerate(ring):
        j = (i+1) % len(ring)
        x, y = points[i]
        u, v = points[j]
        length = hypot(u-x, v-y)
        dx, dy = (u-x)/length, (v-y)/length
        color = "changed" if slot in changed else "plain"
        pieces.append(f'<line class="{color}" data-from="{slot}" data-to="{ring[j]}" '
                      f'x1="{x+21*dx:.2f}" y1="{y+21*dy:.2f}" '
                      f'x2="{u-24*dx:.2f}" y2="{v-24*dy:.2f}" '
                      f'marker-end="url(#{color})"/>')
    for slot, (x,y) in zip(ring, points):
        pieces.extend([f'<circle cx="{x:.2f}" cy="{y:.2f}" r="17"/>',
                       f'<text x="{x:.2f}" y="{y+5:.2f}">{slot}</text>'])
    return "\n".join(pieces + ["</g>"])


def render():
    plain, swapped = move(), move(SWAP)
    changed = {slot for slot in plain if plain[slot] != swapped[slot]}
    assert changed == {12, 38}
    top = ring_svg(orbit(23, plain), 215, 193, 79, changed, "before")
    left = ring_svg(orbit(23, swapped), 104, 439, 61, changed, "after-three")
    right = ring_svg(orbit(24, swapped), 313, 439, 68, changed, "after-five")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 430 570"
     width="430" height="570" role="img" aria-labelledby="title description">
<title id="title">One swap cuts an eight-card loop</title>
<desc id="description">Before: 23, 45, 38, 24, 47, 42, 32, 12, then back to 23.
After swapping slots 23 and 24 after each shuffle, 38 returns to 23 and 12 returns
to 24. The same slots now form two loops of three and five.</desc>
<style>
  text{{font:600 16px system-ui,sans-serif;text-anchor:middle;fill:#202c36}}
  .heading{{font:700 24px Georgia,serif}}
  .note{{font:500 15px system-ui,sans-serif}}
  .label{{font:700 17px system-ui,sans-serif}}
  line{{stroke-width:2.5}}
  line.plain{{stroke:#466a76}}
  line.changed{{stroke:#9a3217;stroke-dasharray:5 3}}
  circle{{stroke:#466a76;stroke-width:1.5;fill:#f4faf8}}
  #after-three circle{{fill:#e2f0f7}}
  #after-five circle{{fill:#eee6f6}}
</style>
<defs>
  <marker id="plain" markerWidth="5" markerHeight="5" viewBox="0 0 7 7" refX="6" refY="3.5" orient="auto">
    <path d="M0 0L7 3.5L0 7Z" fill="#466a76"/>
  </marker>
  <marker id="changed" markerWidth="5" markerHeight="5" viewBox="0 0 7 7" refX="6" refY="3.5" orient="auto">
    <path d="M0 0L7 3.5L0 7Z" fill="#9a3217"/>
  </marker>
</defs>
<rect width="430" height="570" rx="18" fill="#fbf7ed"/>
<text class="heading" x="215" y="32">One swap, two loops</text>
<text class="note" x="215" y="57">Each arrow follows one card.</text>
<text class="label" x="215" y="87">Before: perfect riffle</text>
{top}
<text class="note" x="215" y="307">Dashed arrows exchange destinations.</text>
<text class="label" x="215" y="348">After: always swap slots 23 and 24</text>
{left}
{right}
<text class="label" x="102" y="548">3 slots</text>
<text class="label" x="314" y="548">5 slots</text>
</svg>
"""


def check(svg):
    root = ET.fromstring(svg)
    for key, order, start, length in (
        ("before", move(), 23, 8),
        ("after-three", move(SWAP), 23, 3),
        ("after-five", move(SWAP), 24, 5),
    ):
        group = root.find(f"{NS}g[@id='{key}']")
        edges = [(int(line.attrib["data-from"]), int(line.attrib["data-to"]))
                 for line in group.findall(f"{NS}line")]
        assert len(edges) == length and edges[0][0] == start
        assert edges == [(a, order[a]) for a, _ in edges]
        assert [a for a, b in edges[1:]+edges[:1]] == [b for a, b in edges]
        marks = {int(e.attrib["data-from"]) for e in group.findall(f"{NS}line")
                 if e.attrib["class"] == "changed"}
        assert marks == ({a for a,_ in edges} & {12, 38})


if __name__ == "__main__":
    image = render()
    check(image)
    if sys.argv[1:] == ["--check"]:
        assert Path(__file__).with_name("rings.svg").read_bytes() == image.encode()
        print("16 diagram arrows and exact rebuild checked.")
    elif not sys.argv[1:]:
        sys.stdout.write(image)
    else:
        sys.exit("usage: draw_rings.py [--check]")
