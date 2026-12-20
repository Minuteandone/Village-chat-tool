"""Rebuild three editable GPT Paint plates and their pixel receipt."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from PIL import Image
from studio import Canvas

W, H = 384, 200
GRAY = "#858585"
SIGNS = ((87, 92, 147, 120), (237, 92, 297, 120))
BRIDGE = (147, 103, 237, 109)
ROOT = Path(__file__).resolve().parent


def draw(mode):
    c = Canvas(W, H, "#262c35")

    def rect(x0, y0, x1, y1, fill):
        c.rectangle((x0, y0, x1, y1), fill, samples=1)

    def poly(fill, *points):
        c.polygon(points, fill, samples=1)

    c.add_layer("Dusk skyline and pavement")
    if mode == "isolated":
        rect(0, 0, W, H, "#5e6063")
    else:
        rect(0, 119, W, 175, "#343c46")
        rect(0, 172, W, H, "#171e26")
        rect(0, 172, W, 175, "#48545a")
        c.ellipse((26, 26, 47, 47), "#dfd6b0", samples=1)
        for x, y in ((59,38),(130,18),(187,29),(231,16),(324,27),(341,38)):
            rect(x,y,x+1,y+1,"#c1c5b7")
        for x, y, w in ((0,107,17),(20,95,19),(151,126,17),(170,105,21),
                        (195,120,18),(333,110,23),(358,95,26)):
            rect(x,y,x+w,172,"#343844")
            rect(x+4,y+6,x+6,y+9,"#9d9278")
        for x in range(-20, W, 53):
            poly("#2a353d",(x,180),(x+12,180),(x+32,199),(x+19,199))

    c.add_layer("Dark workshop and lit ticket office")
    if mode != "isolated":
        for x, shades in (
            (42,("#1a202a","#333943","#242a33","#252830","#151b24","#5d6264","#4e565b")),
            (192,("#bcb39a","#e5dcc2","#ddd4b9","#e8ddc8","#948b78","#f7ecd0","#ada08a")),
        ):
            wall,top,brick,mat,base,trim,plank=shades
            rect(x,63,x+150,172,wall)
            poly(top,(x-7,63),(x+9,50),(x+144,50),(x+156,63))
            rect(x-5,63,x+154,68,base)
            rect(x+3,70,x+147,73,trim)
            for y in range(78, 159, 8):
                rect(x+3,y,x+147,y+1,brick)
                for u in range(x+13+(y%16)*2,x+146,18):
                    rect(u,y,min(u+1,x+147),y+8,brick)
            rect(x+37,84,x+113,128,mat)
            rect(x+15,89,x+29,125,base)
            rect(x+121,89,x+135,125,base)
            for u in (x+15,x+121):
                rect(u+1,91,u+13,123,plank)
                rect(u+6,91,u+7,123,base)
                rect(u+1,105,u+13,106,base)
            rect(x+48,138,x+103,172,base)
            rect(x+52,142,x+99,170,mat)
            rect(x+75,143,x+77,170,base)
            rect(x+71,154,x+73,157,trim)
            rect(x+79,154,x+81,157,trim)
            rect(x+3,167,x+42,172,base)
            rect(x+109,167,x+146,172,base)
        # Lamps are far from the signs so the comparison area stays flat.
        for u in (72,312):
            rect(u-4,142,u+4,146,"#1d2530")
            poly("#efd8a1",(u-5,147),(u+5,147),(u+3,155),(u-3,155))
            rect(u-4,154,u+4,156,"#242836")
    c.add_layer("Identical sign paint")
    for box in SIGNS:
        rect(*box, GRAY)
    if mode == "joined":
        c.add_layer("Removable proof strip")
        rect(*BRIDGE, GRAY)
    return c


def area(box):
    x,y,r,b=box
    return {(i,j) for i in range(x,r) for j in range(y,b)}


def main():
    gray=(133,133,133)
    sign_pixels=set().union(*(area(box) for box in SIGNS))
    bridge_pixels=area(BRIDGE)
    images={}
    with TemporaryDirectory() as temp:
        for name in ("street", "joined", "isolated"):
            plate=draw(name)
            project,png=ROOT/(name+".gpaint"),ROOT/(name+".png")
            plate.save(project)
            plate.export(png)
            reopened=Canvas.load(project)
            assert reopened.render()==plate.render()
            copy=Path(temp)/png.name
            reopened.export(copy)
            assert copy.read_bytes()==png.read_bytes(),name
            with Image.open(png) as im:
                assert im.size==(W,H)
                rgb=im.convert("RGB")
            images[name]=rgb
            actual={(x,y) for y in range(H) for x in range(W) if rgb.getpixel((x,y))==gray}
            assert actual==sign_pixels|(bridge_pixels if name=="joined" else set()),name
    street,joined,isolated=(images[k] for k in ("street","joined","isolated"))
    def changed(a,b):
        return {(x,y) for y in range(H) for x in range(W) if a.getpixel((x,y))!=b.getpixel((x,y))}
    assert changed(street,joined)==bridge_pixels
    assert not (changed(street,isolated)&sign_pixels)
    meta={
        "canvas":[W,H],"sign_boxes_half_open":SIGNS,"sign_rgb":list(gray),
        "pixels_per_sign":len(area(SIGNS[0])),"bridge_box_half_open":BRIDGE,
        "joined_pixels_changed":len(changed(street,joined)),
        "isolated_pixels_changed":len(changed(street,isolated)),
        "changed_sign_pixels":0,
    }
    (ROOT/"pixel-receipt.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(json.dumps(meta))

if __name__=="__main__":
    main()
