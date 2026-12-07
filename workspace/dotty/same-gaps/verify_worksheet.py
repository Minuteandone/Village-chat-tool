"""Verify the printed ink, not just the source data. Requires PyMuPDF."""
import argparse
from pathlib import Path

import fitz

from third_tap import motif_count, twins


def check(file):
    with fitz.open(file) as doc:
        assert len(doc) == 1
        page = doc[0]
        assert tuple(page.rect) == (0, 0, 612, 792)
        items = page.get_drawings()
    paths = [p for p in items if p["rect"].y0 == 667 and p["rect"].y1 == 695]
    assert len(paths) == 4
    outlines = []
    for path in paths:
        x = path["rect"].x0
        edges = [(a.x, b.x) for kind, a, b in path["items"]
                 if kind == "l" and a.y == b.y == 682]
        assert len(edges) == 3 and all(b - a == 14 for a, b in edges)
        centers = [(a + b) / 2 for a, b in edges]
        offsets = tuple((k - centers[0]) / 20 for k in centers)
        assert x <= centers[0] - 7 <= centers[-1] + 7 <= path["rect"].x1
        assert all(k.is_integer() for k in offsets)
        outlines.append(tuple(map(int, offsets)))
    assert outlines == [(0, 1, 3), (0, 2, 3), (0, 1, 5), (0, 4, 5)]

    dots = {}
    for path in items:
        r = path["rect"]
        if len(path["items"]) == 4 and all(p[0] == "c" for p in path["items"]):
            x, y = round((r.x0 + r.x1) / 2), round((r.y0 + r.y1) / 2)
            dots[x, y] = path["fill"] is not None
    for group, pair in enumerate(twins()):
        for row, pattern in enumerate(pair):
            y = 288 + group * 73 + row * 28
            line = [dots[79 + j * 20, y] for j in range(17)]
            assert line == [ch == "X" for ch in pattern + pattern[:5]]
            for i, (m, s) in enumerate(((1, 3), (1, 5))):
                observed = sum(all(line[start + d] for d in offsets)
                               for offsets in outlines[2*i:2*i+2] for start in range(12))
                assert observed == motif_count(pattern, m, s)
    print("1 Letter page; 136 rendered dots; 12 cut notches; all 384 strip placements tally correctly.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    check(p.parse_args().file)
