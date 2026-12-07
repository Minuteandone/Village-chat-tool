"""Draw both matches around the seam in the third row of The Third Tap."""
from third_tap import twins

W, H = 760, 378
START, SPAN, PITCH, LEFT = 8, 5, 72, 234
SHAPES = ((0, 1, 5), (0, 4, 5))
BG, INK, MUTED, TEAL = "#f7f2e8", "#232a31", "#57616b", "#0d756d"


def svg():
    pattern = twins()[2][1]
    indices = [(START + i) % len(pattern) for i in range(SPAN + 1)]
    cells = [pattern[i] for i in indices]
    assert all(cells[offset] == "X" for shape in SHAPES for offset in shape)
    rows = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title caption">',
        '<title id="title">Two matches at the same starting tick</title>',
        '<desc id="caption">Both strips start at tick 8. One looks through holes at ticks 8, 9 and 1. The flipped strip looks through holes at ticks 8, 0 and 1. The ring wraps from 11 to 0.</desc>',
        f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>',
        f'<g font-family="sans-serif" fill="{INK}">',
        '<text x="34" y="52" font-size="27" font-weight="bold">Two matches at the same starting tick</text>',
        f'<text x="34" y="82" font-size="16" fill="{MUTED}">The long strip on loop B, row three</text>',
    ]
    seam = LEFT + 3.5 * PITCH
    rows += [f'<path d="M{seam:g} 150V327" stroke="#8e7460" stroke-width="2" stroke-dasharray="4 5"/>',
             f'<text x="{seam:g}" y="340" font-size="13" text-anchor="middle" fill="{MUTED}">wrap</text>',
             '<text x="34" y="130" font-size="16">Tick on the ring</text>']
    for index, number in enumerate(indices):
        x = LEFT + index * PITCH
        rows.append(f'<text x="{x}" y="130" font-size="20" text-anchor="middle">{number}</text>')
    for y, label, shape in zip((197, 284), ("Long strip", "Flipped strip"), SHAPES):
        rows.extend([f'<rect x="{LEFT-29}" y="{y-30}" width="{SPAN*PITCH+58}" height="60" rx="12" fill="#e6eae1"/>',
                     f'<text x="34" y="{y+6}" font-size="19" font-weight="bold">{label}</text>'])
        for index in range(len(cells)):
            x = LEFT + index * PITCH
            if index in shape:
                rows.append(f'<circle cx="{x}" cy="{y}" r="20" fill="{TEAL}"/>')
                rows.append(f'<text x="{x}" y="{y+6}" fill="#fff" font-size="17" font-weight="bold" text-anchor="middle">X</text>')
            else:
                rows.append(f'<circle cx="{x}" cy="{y}" r="3" fill="{MUTED}"/>')
    rows.extend([f'<text x="34" y="350" font-size="14" fill="{MUTED}">X = hit through a hole. Dots are covered and do not count.</text>',
                 '</g>', '</svg>'])
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    print(svg(), end="")
