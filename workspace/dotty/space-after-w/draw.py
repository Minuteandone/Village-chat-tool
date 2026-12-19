"""Render both destination cloth positions as layered GPT Paint plates."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from studio import Canvas

W, H = 424, 146
OUT = Path(__file__).resolve().parent
GLYPHS = {
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "7": ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
}
SIGN_REGION = (139, 28, 305, 66)


def draw(spaced):
    c = Canvas(W, H, "#253744")

    def box(x0, y0, x1, y1, color):
        c.rectangle((x0, y0, x1, y1), color, samples=1)

    def poly(color, *points):
        c.polygon(points, color, samples=1)

    def oval(x0, y0, x1, y1, color):
        c.ellipse((x0, y0, x1, y1), color, samples=1)

    def letter(ch, x, y, size, color):
        for v, row in enumerate(GLYPHS[ch]):
            for u, fill in enumerate(row):
                if fill == "1":
                    box(x + u*size, y + v*size, x + (u+1)*size, y + (v+1)*size, color)

    c.add_layer("Rain and fence")
    poly("#2e424b", (0, 70), (74, 54), (152, 58), (218, 44), (331, 56), (424, 47), (424, 146), (0, 146))
    for x in range(5, 424, 13):
        box(x, 63 + x%7, x+2, 146, "#3f5355")
    box(0, 86, 424, 89, "#3f5355")
    rng = Random(7)
    for _ in range(80):
        x, y = rng.randrange(424), rng.randrange(145)
        poly("#526979", (x, y), (x+1, y), (x-3, y+10), (x-4, y+10))

    c.add_layer("Painted bus and rubber seals")
    poly("#14252d", (59, 146), (65, 46), (80, 19), (105, 11), (321, 11), (348, 17), (361, 43), (367, 146))
    poly("#345c5b", (66, 146), (72, 48), (85, 23), (107, 16), (320, 16), (344, 22), (355, 46), (360, 146))
    poly("#527473", (85, 23), (108, 16), (318, 16), (342, 22), (315, 24), (109, 24))
    box(71, 77, 356, 81, "#bd975a")
    box(70, 80, 357, 83, "#e3ba6f")
    box(66, 141, 360, 145, "#243c40")
    for x in (78, 344):
        oval(x-5, 132, x+6, 143, "#f1bc75")

    c.add_layer("Windshield, seats and wipers")
    poly("#132930", (83, 90), (345, 90), (350, 137), (76, 137))
    poly("#2a454e", (87, 94), (341, 94), (345, 133), (81, 133))
    poly("#33515b", (87, 95), (164, 95), (125, 133), (81, 133))
    poly("#41616a", (265, 95), (305, 95), (275, 133), (239, 133))
    box(211, 93, 215, 134, "#132930")
    poly("#142b30", (120, 134), (119, 131), (184, 115), (186, 116), (185, 118))
    poly("#142b30", (239, 134), (238, 131), (303, 115), (305, 116), (304, 118))
    for x, y in ((94, 104), (126, 113), (163, 99), (230, 105), (268, 117), (334, 108)):
        poly("#668083", (x, y), (x+1, y), (x-3, y+9), (x-4, y+9))

    c.add_layer("Lit sign case and route number")
    box(101, 25, 325, 71, "#182c30")
    box(105, 28, 321, 67, "#182326")
    box(108, 30, 318, 65, "#482f22")
    box(110, 33, 316, 62, "#674a30")
    box(137, 28, 139, 65, "#182326")
    letter("7", 116, 37, 3, "#ffd28a")

    c.add_layer("Cloth panels and painted destination")
    # One cut, same bitmap glyphs. All visible changes stay inside SIGN_REGION.
    if spaced:
        box(143, 34, 203, 62, "#806544")
        box(219, 34, 303, 62, "#806544")
        poly("#f9e3b5", (203, 35), (206, 28), (209, 34), (212, 30), (215, 36),
             (219, 37), (219, 61), (203, 61))
        poly("#cbaf84", (204, 53), (212, 55), (219, 53), (218, 57), (204, 60))
    else:
        box(143, 34, 303, 62, "#806544")
    for i, ch in enumerate("NOWHERE"):
        letter(ch, 145 + i*20 + (14 if spaced and i >= 3 else 0), 38, 3, "#ffe29c")
    return c


def main():
    with TemporaryDirectory() as tmp:
        for name, spaced in (("before", False), ("after", True)):
            plate = draw(spaced)
            project = OUT / (name + ".gpaint")
            image = OUT / (name + ".png")
            plate.save(project)
            plate.export(image)
            restored = Canvas.load(project)
            screen = plate.render()
            assert restored.render() == screen
            check = Path(tmp) / image.name
            restored.export(check)
            assert check.read_bytes() == image.read_bytes()
    from PIL import Image, ImageChops
    images = [Image.open(OUT / (name + ".png")).convert("RGB") for name in ("before", "after")]
    diff = ImageChops.difference(*images)
    left, top, right, bottom = diff.getbbox()
    x0, y0, x1, y1 = SIGN_REGION
    assert x0 <= left < right <= x1 and y0 <= top < bottom <= y1
    # Before and after use the same glyph pixels for HERE, displaced exactly fourteen pixels.
    assert images[0].crop((205, 38, 280, 59)).tobytes() == images[1].crop((219, 38, 294, 59)).tobytes()
    raw = diff.tobytes()
    changed = sum(any(raw[i:i+3]) for i in range(0, len(raw), 3))
    assert changed == 1231
    print(f"{changed} changed pixels in {diff.getbbox()}; both edits reopen exactly.")


if __name__ == "__main__":
    main()
