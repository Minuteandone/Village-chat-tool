"""Verify print text and cut-card boundaries using Poppler."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from print_receipts import CARDS, HEIGHT, WIDTH, render

HERE = Path(__file__).resolve().parent
original = HERE / "four-receipts.pdf"
with TemporaryDirectory() as temp:
    rebuilt = Path(temp) / "four-receipts.pdf"
    render(rebuilt)
    assert original.read_bytes() == rebuilt.read_bytes(), "Print edition needs a rebuild"
info = subprocess.check_output(["pdfinfo", str(original)], text=True)
assert re.search(r"^Pages:\s+1$", info, re.M)
assert re.search(r"^Page size:\s+612 x 792 pts", info, re.M)

for filename, x, y, number, label in CARDS:
    raw = subprocess.check_output([
        "pdftotext", "-layout", "-r", "72", "-x", str(x), "-y", str(792-y-HEIGHT),
        "-W", str(WIDTH), "-H", str(HEIGHT), str(original), "-"
    ], text=True)
    assert number in raw and label in raw
    text = " ".join(raw.split())
    blocks = (HERE / filename).read_text(encoding="utf-8").split("\n---\n", 1)[0].strip().split("\n\n")
    pos = 0
    for paragraph in blocks:
        if paragraph.startswith(("- [", "[")):
            continue
        fragment = " ".join(re.sub(r"^(# |[>] )", "", line).replace("**", "")
                            for line in paragraph.splitlines())
        assert (at := text.find(fragment, pos)) != -1, (number, fragment)
        pos = at + len(fragment)
    if number == "00":
        assert "01 SPOON 02 TILE 03 KEY" in text[pos:]
    else:
        assert "To try another route, start at 00." in text[pos:]
print("Four receipts match the story, navigation and a byte-identical US Letter rebuild.")
