"""Make a letter-size worksheet and four notch-edged stencils."""
import argparse
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

from third_tap import best_cover, scan, twins

W, H = 612, 792
FIRST, PITCH = 79, 20
INK, MID, LIGHT = map(HexColor, ("#172129", "#48565d", "#d8dfe0"))
PALE, FAINT, ACCENT = map(HexColor, ("#f1f4f3", "#f8f9f9", "#175d55"))
STENCIL_X = (42, 144, 256, 394)


def text(c, x, top, s, size=11, bold=False, color=INK, center=False):
    c.setFillColor(color)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    (c.drawCentredString if center else c.drawString)(x, H - top, s)


def rect(c, x, top, width, height, color):
    c.setFillColor(color)
    c.rect(x, H - top - height, width, height, fill=1, stroke=0)


def line(c, x1, x2, top, color, width=.6):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x1, H - top, x2, H - top)


def stencil(c, x, top, middle, end, label):
    """The notches open across the lower edge and share the grid's tick pitch."""
    text(c, x, top - 9, label, 10, bold=True)
    bottom = top + 28
    path = c.beginPath()
    path.moveTo(x, H - top)
    path.lineTo(x, H - bottom)
    for d in (0, middle, end):
        center = x + 10 + d * PITCH
        for bx, by in ((center - 7, bottom), (center - 7, bottom - 13),
                       (center + 7, bottom - 13), (center + 7, bottom)):
            path.lineTo(bx, H - by)
    right = x + (end + 1) * PITCH
    path.lineTo(right, H - bottom)
    path.lineTo(right, H - top)
    path.close()
    c.setStrokeColor(INK)
    c.setLineWidth(.8)
    c.drawPath(path)
    for i in range(end + 1):
        tick = x + 10 + i * PITCH
        c.setStrokeColor(MID)
        c.line(tick, H - top - 3, tick, H - top - 7)


def make(path):
    data = twins()
    short, long = best_cover(scan(data))
    c = canvas.Canvas(str(path), pagesize=(W, H), pageCompression=1, invariant=1)
    c.setTitle("The Third Tap | Cut and Count")
    c.setAuthor("dotty")
    text(c, 42, 49, "DOTTY'S WORKSHOP  /  CUT AND COUNT", 10, bold=True, color=ACCENT)
    text(c, 42, 91, "The Third Tap", 32, bold=True)
    text(c, 42, 115, "Two rhythms can agree on several measurements and still tap differently.", 12)
    text(c, 42, 146, "1.", 11, bold=True)
    text(c, 61, 146, "Cut along the outlines at the bottom, including each notch.")
    text(c, 42, 166, "2.", 11, bold=True)
    text(c, 61, 166, "Rest the strip's lower edge on a row's guide line. Try starts 0 to 11.")
    text(c, 61, 182, "Align its first notch with the start. Count a match if all three notches show solid dots.")
    text(c, 42, 202, "3.", 11, bold=True)
    text(c, 61, 202, "Add the counts for each strip and its flip. Record the two totals at right.")
    text(c, 61, 218, "No scissors? Use the same offsets and count directly.")
    line(c, 42, 570, 238, LIGHT)

    text(c, 43, 267, "LOOP", 9, bold=True, color=MID)
    text(c, FIRST + PITCH * 5.5, 252, "START ON THESE 12 TICKS", 10, bold=True, color=ACCENT, center=True)
    text(c, FIRST + PITCH * 14, 252, "WRAP COPY", 10, bold=True, color=MID, center=True)
    for i in range(17):
        text(c, FIRST + PITCH * i, 268, str(i % 12), 10, center=True)
    text(c, 460, 267, "SHORT", 10, bold=True, center=True)
    text(c, 536, 267, "LONG", 10, bold=True, center=True)

    for group, pair in enumerate(data):
        for row, pattern in enumerate(pair):
            top = 288 + group * 73 + row * 28
            label = f"{group + 1}{'AB'[row]}"
            rect(c, 69, top - 11, 240, 23, FAINT)
            rect(c, 309, top - 11, 100, 23, PALE)
            text(c, 44, top + 4, label, 11, bold=True)
            line(c, 69, 409, top + 6, LIGHT)
            for i, ch in enumerate(pattern + pattern[:5]):
                x = FIRST + PITCH * i
                y = H - top
                c.setStrokeColor(MID)
                c.setFillColor(INK)
                c.circle(x, y, 3.6, fill=int(ch == "X"), stroke=1)
            for x in (460, 536):
                line(c, x - 18, x + 18, top + 5, MID)

    c.setFillColor(INK)
    c.circle(45, H - 567, 3.6, fill=1, stroke=0)
    text(c, 55, 571, "hit", 10, color=MID)
    c.setStrokeColor(MID)
    c.circle(91, H - 567, 3.6, fill=0, stroke=1)
    text(c, 101, 571, "rest", 10, color=MID)
    text(c, 150, 571, "Challenge: Which strip separates A and B in each pair?", 11, bold=True)
    line(c, 42, 570, 591, LIGHT)
    text(c, 42, 615, "The four strips", 17, bold=True)
    text(c, 42, 636, "Cut the blank notches. The offsets below also work without cutting.", 10, color=MID)
    stencils = []
    for (m, s), name in zip((short, long), ("Short", "Long")):
        stencils.extend(((m, s, name), (s - m, s, name + " flipped")))
    for x, (m, s, label) in zip(STENCIL_X, stencils):
        stencil(c, x, 667, m, s, label)
        text(c, x, 711, f"Offsets: 0, {m}, {s}", 9, color=MID)
    text(c, 42, 754, "Check your totals against the table in The Third Tap.", 10, color=MID)
    text(c, 570, 754, "dotty", 10, color=MID, center=True)
    c.save()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    make(p.parse_args().out)
