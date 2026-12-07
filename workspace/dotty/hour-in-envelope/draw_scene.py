"""Draw the post office scene as an editable GPT Paint project."""
import argparse
from pathlib import Path

from gpt_paint import Canvas


def draw():
    c = Canvas(200, 124, "#181e36")
    c.set_quality(1)

    def poly(points, fill):
        c.polygon(points, fill)

    def box(x, y, w, h, fill):
        poly([(x, y), (x+w, y), (x+w, y+h), (x, y+h)], fill)

    def line(points, fill, width=1):
        c.stroke(points, fill, width=width)

    def oval(x, y, w, h, fill):
        c.ellipse((x, y, x+w, y+h), fill)

    c.add_layer("Rain and the empty street")
    poly([(0, 32), (19, 25), (19, 71), (31, 67), (31, 36), (57, 41),
          (57, 99), (0, 99)], "#222a43")
    line([(0, 67), (50, 63)], "#313650")
    for x, y, w in ((3, 44, 3), (12, 47, 3), (33, 52, 4), (45, 63, 2)):
        box(x, y, w, 7, "#39415a")
    box(0, 99, 200, 25, "#24263c")
    poly([(0, 110), (71, 101), (106, 106), (70, 119), (0, 121)], "#2f354d")
    for x, y, w in ((3, 109, 16), (5, 118, 24), (41, 110, 19), (14, 113, 7),
                    (141, 119, 27), (95, 116, 41), (32, 106, 12)):
        line([(x,y),(x+w,y)], "#4c5272")
    for x,y,n in ((6,7,6),(18,14,7),(31,3,4),(44,22,6),(7,33,7),(30,49,9),
                  (13,59,4),(42,75,6),(19,83,8),(4,90,4),(51,9,6),(54,60,4),
                  (32,27,5),(48,89,4),(22,96,4),(196,68,6),(17,26,5),(37,91,4)):
        line([(x,y),(x-2,y+n)], "#465778")

    c.add_layer("Boarded storefront")
    poly([(48, 97), (58, 90), (186, 90), (199, 98), (199, 110),
          (47, 112)], "#161b2c")
    poly([(49, 97), (189, 97), (199, 103), (62, 107), (47, 103)], "#55526a")
    box(56, 33, 137, 66, "#33344e")
    box(62, 36, 124, 61, "#3a3d59")
    poly([(45, 36), (59, 22), (184, 22), (198, 36)], "#262b46")
    poly([(49, 33), (61, 23), (183, 23), (196, 33)], "#4b526d")
    line([(49,34),(196,34)],"#71819a",2)
    for y in (47, 58, 70, 82, 94):
        line([(60,y),(190,y)], "#4b4f6a")
    for y, x in ((43,67),(71,72),(78,183),(90,64)):
        box(x,y,5,2,"#565976")
    box(71, 44, 41, 43, "#22263e")
    box(75, 48, 33, 34, "#293855")
    line([(91,49),(91,81)],"#68708b")
    line([(76,63),(107,63)],"#56657e")
    for x, y in ((77,51),(81,55),(96,68)):
        line([(x,y+6),(x+5,y)],"#445574")
    box(74, 86, 35, 2, "#66718d")
    # On the door: a small painted envelope, not a written sign.
    box(124, 41, 51, 56, "#212942")
    box(127, 44, 46, 52, "#4b4159")
    box(133, 49, 33, 24, "#826170")
    box(135, 51, 29, 19, "#a47575")
    poly([(141,54),(157,54),(159,63),(142,63)],"#eac7a0")
    line([(142,55),(150,60),(157,55)],"#ad666a")
    line([(132,95),(174,95)],"#89788a")
    box(164, 83, 4, 3, "#d59b74")

    c.add_layer("The slot keeps its light")
    poly([(140,77),(159,77),(177,111),(79,111),(107,97)],"#615068")
    poly([(145,77),(156,77),(173,109),(100,109)],"#87677a")
    poly([(148,77),(154,77),(165,104),(121,105)],"#ba8279")
    for x,y,w,fill in ((103,109,25,"#a17b87"),(120,113,28,"#8b687b"),
                       (156,108,22,"#9a7487"),(120,105,11,"#cb978a")):
        line([(x,y),(x+w,y)],fill)
    box(138, 75, 23, 5, "#25263b")
    box(140, 76, 19, 2, "#ffc78a")
    box(143, 76, 11, 1, "#fff1ba")
    box(137, 80, 25, 1, "#a47984")

    c.add_layer("Moth in rain boots")
    oval(75, 106, 34, 5, "#313248")
    line([(85, 97),(84,105),(79,105)], "#513d57", 3)
    line([(97, 96),(98,104),(105,104)], "#5c435c", 3)
    box(78,104,10,3,"#8e6679")
    box(96,104,10,3,"#996c7a")
    poly([(88,74),(76,70),(71,72),(72,82),(81,94),(89,98),(98,95),
          (101,84),(97,75)], "#24263b")
    poly([(87,76),(76,73),(74,76),(78,84),(83,89),(91,93),(96,89),
          (96,80)], "#ad777f")
    poly([(88,78),(76,75),(78,81),(84,87),(91,90),(93,83)],"#d69b91")
    line([(79,76),(84,80),(90,81),(93,84)],"#f2be9f")
    line([(79,84),(83,85),(85,89)],"#694e69")
    oval(88, 79, 14, 18, "#e5a99b")
    oval(99, 72, 15, 12, "#f2c19f")
    oval(108, 76, 2, 3, "#28243a")
    line([(101,74),(96,66),(90,65),(88,67)],"#e2b3a3")
    line([(107,72),(104,64),(100,63)],"#f0c1a8")
    line([(103,86),(110,89),(116,84)],"#f1beaa",2)
    line([(101,91),(109,94),(117,89)],"#a36f7e",2)
    poly([(114,82),(128,77),(131,84),(117,89)],"#ffe0aa")
    line([(115,82),(123,84),(128,78)],"#b57e7d")
    line([(118,88),(130,84)],"#d19d89")
    box(123,79,2,1,"#fff3c4")
    return c


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    directory = parser.parse_args().out
    directory.mkdir(parents=True, exist_ok=True)
    project = directory / "hour-in-the-envelope.gpaint"
    image = directory / "hour-in-the-envelope.png"
    reopened = directory / "reopened.png"
    painting = draw()
    painting.save(str(project))
    painting.export(str(image))
    loaded = Canvas.load(str(project))
    assert loaded.width == 200 and loaded.height == 124
    assert [loaded.layer_info(i, colors=0)["name"] for i in range(1, len(loaded.layers))] == [
        "Rain and the empty street", "Boarded storefront",
        "The slot keeps its light", "Moth in rain boots",
    ]
    loaded.export(str(reopened))
    assert image.read_bytes() == reopened.read_bytes()
    reopened.unlink()
    print("200 by 124 pixels; editable project renders the same image after reopening.")


if __name__ == "__main__":
    main()
