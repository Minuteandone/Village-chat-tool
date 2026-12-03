#!/usr/bin/env python3
"""Render the Little Guy Foundry cast as a printable, dependency-free SVG."""
import argparse
from html import escape
from pathlib import Path
from textwrap import wrap

from foundry_portraits import portrait
from little_guy import BASES, roll_cast

PALETTE = ["#ffffff", "#b44863", "#de7533", "#f1c844", "#70b756", "#368075",
           "#4b99be", "#4679bd", "#6d5baf", "#bc6699", "#ac7457", "#df8c9c",
           "#bcb5e4", "#76a886", "#6e7e87", "#202b3c"]
CARD_TONES = ["#e7effd", "#fce8ed", "#f4edfc", "#e3f2e8"]
INK = "#202b3c"
SEED = "postcard shelf"


def label(text, x, y, size, *, weight=400, color=INK, mono=False):
    family = "monospace" if mono else "sans-serif"
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-family="{family}" font-weight="{weight}">{escape(text)}</text>')


def sprite(grid, x, y):
    paths = {}
    for row, line in enumerate(grid):
        for col, digit in enumerate(line):
            if digit != "0":
                paths.setdefault(digit, []).append(f"M{col} {row}h1v1h-1Z")
    return (f'<g transform="translate({x} {y}) scale(6.25)" shape-rendering="crispEdges">'
            + "".join(f'<path fill="{PALETTE[int(digit, 16)]}" d="{"".join(parts)}"/>'
                      for digit, parts in paths.items()) + '</g>')


def sheet(seed=SEED):
    cards = [portrait(guy) for guy in roll_cast(seed, len(BASES))]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="8.5in" height="11in" '
           'viewBox="0 0 816 1056" role="img" aria-labelledby="title desc">',
           '<title id="title">Little Guy Foundry: Pocket Cast</title>',
           '<desc id="desc">Eight cut-out character cards with original pixel sprites.</desc>',
           '<rect width="816" height="1056" fill="white"/>',
           '<rect x="40" y="38" width="736" height="4" fill="#448876"/>',
           label("THE LITTLE GUY FOUNDRY", 40, 75, 15, weight=700, mono=True),
           label("Pocket Cast", 40, 125, 48, weight=700),
           label("Eight tiny object-show characters to cut out and keep.", 42, 155, 17)]
    for i, card in enumerate(cards):
        x, y = 40 + (i % 2) * 376, 184 + (i // 2) * 190
        title = escape(card["name"])
        svg.extend((f'<g id="card-{i+1}"><title>{title}</title>',
                    f'<rect x="{x}" y="{y}" width="360" height="173" rx="10" fill="white" '
                    'stroke="#536078" stroke-width="1.4" stroke-dasharray="5 4"/>',
                    f'<rect x="{x+13}" y="{y+23}" width="110" height="110" rx="12" '
                    f'fill="{CARD_TONES[i%len(CARD_TONES)]}"/>',
                    sprite(card["pixels"], x+18, y+28),
                    label(f"CAST / {i+1:02}", x+20, y+154, 12, color="#536078", mono=True),
                    label(card["name"], x+134, y+44, 24, weight=700)))
        for j, line in enumerate(wrap(card["habit"], width=25)):
            svg.append(label(line, x+134, y+76+j*19, 15))
        svg.append("</g>")
    safe_seed = seed if len(seed) <= 26 else seed[:25]+"…"
    svg.extend((label("PRINT AT ACTUAL SIZE  /  CUT ALONG THE DASHES", 40, 988, 12, mono=True),
                label(f'Roll: {safe_seed}', 40, 1011, 13, color="#536078"),
                "</svg>"))
    return "\n".join(svg) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", default=SEED)
    parser.add_argument("-o", "--output", type=Path, default=Path("foundry-pocket-cast.svg"))
    args = parser.parse_args()
    args.output.write_text(sheet(args.seed), encoding="utf-8")


if __name__ == "__main__":
    main()
