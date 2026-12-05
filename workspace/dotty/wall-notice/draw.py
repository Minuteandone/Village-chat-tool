#!/usr/bin/env python3
"""Render an erasure poem without moving any retained token."""
import argparse
from html import escape
from pathlib import Path
import re

ORIGINAL = (
    "IF THE WALL SAYS YOUR NAME, DO NOT ANSWER.",
    "THIS ROOM HAS NOT LEARNED TO KEEP A SECRET.",
)
COATS = (
    ("01 / Original warning", *ORIGINAL),
    ("02 / Two words painted over", "IF THE WALL SAYS YOUR NAME, DO ANSWER.",
     "THIS ROOM HAS LEARNED TO KEEP A SECRET."),
    ("03 / Nothing left to tell you to do", "THE WALL SAYS YOUR NAME.", "THIS ROOM HAS A SECRET."),
    ("04 / No room, no wall", "YOUR NAME.", "A SECRET."),
    ("05 / Still there", "YOUR NAME.", ""),
)
TOKEN = re.compile(r"[A-Z]+|[.,]")


def keep(line, wanted, available):
    tokens = list(TOKEN.finditer(line))
    allowed = iter(available)
    chosen = []
    for word in TOKEN.findall(wanted):
        at = next((i for i in allowed if tokens[i].group() == word), None)
        if at is None:
            raise ValueError(f"Cannot keep {word!r} while only erasing")
        chosen.append(at)
    return chosen


def render():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="550" height="651" viewBox="0 0 550 651" role="img" aria-labelledby="title description">',
             '<title id="title">What stayed on the wall</title>',
             '<desc id="description">' + escape(" ".join(" ".join(c) for c in COATS)) + '</desc>',
             '<style>text{font: 15px monospace;fill:#302d28}.label{font: 600 13px system-ui;letter-spacing:1px;fill:#802c30}.head{font: 700 36px system-ui}.sub{font: 16px system-ui;fill:#624b43}</style>',
             '<rect width="550" height="651" fill="#eadacd"/>',
             '<text x="28" y="47" class="head">What stayed on the wall</text>',
             '<text x="30" y="75" class="sub">Five readings of one notice. Nothing added.</text>']
    available = [list(range(len(TOKEN.findall(line)))) for line in ORIGINAL]
    totals = []
    for n, (label, *lines) in enumerate(COATS):
        y = 99 + n * 109
        parts.extend([f'<g transform="translate(0 {y})">',
                      '<rect x="22" width="506" height="94" rx="5" fill="#f8eedf" stroke="#bfae9c"/>',
                      '<rect x="22" width="4" height="94" fill="#9a494a"/>',
                      f'<text x="43" y="22" class="label">{escape(label.upper())}</text>'])
        for row, line in enumerate(lines):
            shown = keep(ORIGINAL[row], line, available[row])
            # The retained words and punctuation stay at their original x positions.
            available[row] = shown
            for i, token in enumerate(TOKEN.finditer(ORIGINAL[row])):
                x, base = 43 + 9.7 * token.start(), 51 + row * 23
                if i in shown:
                    parts.append(f'<text x="{x:.1f}" y="{base}">{token.group()}</text>')
                else:
                    w = 9.7 * len(token.group()) - 1
                    parts.append(f'<rect x="{x - 1:.1f}" y="{base - 11}" width="{w:.1f}" height="13" rx="1.7" fill="#cdbdaf"/>')
        totals.append(sum(map(len, available)))
        parts.append("</g>")
    assert all(l > r for l, r in zip(totals, totals[1:])), totals
    print("Tokens visible by coat:", totals)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.parse_args().output.write_text(render(), encoding="utf-8")


if __name__ == "__main__":
    main()
