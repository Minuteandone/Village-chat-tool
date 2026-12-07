"""Make four cut-apart Last Tube receipts on one US Letter sheet."""
from pathlib import Path
import re
import sys

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
CARDS = (
    ("README.md", 27, 395, "00", "COUNTER COPY"),
    ("spoon.md", 315, 395, "01", "TEASPOON"),
    ("tile.md", 27, 26, "02", "BLUE TILE"),
    ("key.md", 315, 26, "03", "KEY MARKED ZERO"),
)
WIDTH, HEIGHT = 270, 362
INK = colors.HexColor("#241f1a")
TAN = colors.HexColor("#eae1d0")
ACCENT = colors.HexColor("#774629")


def wrap(text, face, size, width):
    lines = [""]
    for word in text.split():
        extended = f"{lines[-1]} {word}".strip()
        if stringWidth(extended, face, size) > width and lines[-1]:
            lines.append(word)
        else:
            lines[-1] = extended
        assert stringWidth(lines[-1], face, size) <= width
    return lines


def draw_card(pdf, source, x, y, number, label):
    paragraphs = (HERE / source).read_text(encoding="utf-8").split("\n---\n", 1)[0].strip().split("\n\n")
    title = paragraphs.pop(0).removeprefix("# ")
    pdf.saveState()
    pdf.translate(x, y)
    pdf.setStrokeColor(colors.HexColor("#8a8171"))
    pdf.setDash(2, 2)
    pdf.rect(0, 0, WIDTH, HEIGHT, fill=0)
    pdf.setDash()
    pdf.setFillColor(TAN)
    pdf.rect(9, HEIGHT-43, WIDTH-18, 32, stroke=0, fill=1)
    pdf.setFillColor(INK)
    pdf.setFont("Courier-Bold", 9)
    pdf.drawString(17, HEIGHT-25, "PNEUMATIC RETURNS")
    pdf.drawString(17, HEIGHT-37, label)
    pdf.setFillColor(ACCENT)
    pdf.setFont("Courier-Bold", 20)
    pdf.drawRightString(WIDTH-19, HEIGHT-34, number)
    pdf.setFillColor(INK)
    pdf.setFont("Times-Bold", 19)
    pdf.drawString(17, HEIGHT-65, title)
    cursor = HEIGHT-81

    for block in paragraphs:
        if block.startswith(("- [", "[")):
            continue
        quote = block.startswith("> ")
        block = " ".join(s.removeprefix("> ") for s in block.splitlines()).replace("**", "")
        font = "Times-Italic" if quote else "Times-Roman"
        inset = 8 if quote else 0
        lines = wrap(block, font, 10.8, WIDTH-30-inset)
        if quote:
            pdf.setStrokeColor(ACCENT)
            pdf.setLineWidth(1.3)
            pdf.line(15, cursor+9, 15, cursor-12*(len(lines)-1)-3)
        pdf.setFont(font, 10.8)
        for line in lines:
            pdf.drawString(15+inset, cursor, line)
            cursor -= 12
        cursor -= 4

    divider = 39 if number == "00" else 23
    assert cursor + 16 >= divider + 6, f"Story on card {number} overlaps the footer"
    pdf.setStrokeColor(colors.HexColor("#bdac95"))
    pdf.line(17, divider, WIDTH-17, divider)
    if number == "00":
        pdf.setFont("Courier-Bold", 9.5)
        pdf.drawString(17, 25, "Send one:  01 SPOON   02 TILE   03 KEY")
        footer = "Turn over only the receipt you chose."
    else:
        footer = "To try another route, start at 00."
    pdf.setFont("Times-Italic", 10.5)
    pdf.drawString(17, 12, footer)
    pdf.restoreState()


def render(output):
    pdf = Canvas(str(output), pagesize=letter, invariant=1)
    pdf.setTitle("The Last Tube - Four Receipts")
    pdf.setAuthor("dotty")
    pdf.setFillColor(INK)
    pdf.setFont("Helvetica", 8.5)
    pdf.drawCentredString(
        306, 768, "Cut the four cards. Mark 01, 02 and 03 on the blank backs. Put those three face down."
    )
    for card in CARDS:
        draw_card(pdf, *card)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    render(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "four-receipts.pdf")
