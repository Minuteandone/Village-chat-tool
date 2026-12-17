"""Build a single offline reader from the two exact GPT Paint PNG exports."""
import argparse
import base64
from html import escape
import json
from pathlib import Path
import re
import struct
import zlib

HERE = Path(__file__).resolve().parent
SIGNATURE = b"\x89PNG\r\n\x1a\n"
COVER = bytes.fromhex("a7a19bff")


def png_pixels(png):
    """Read the opaque RGBA, unfiltered rows used by this painter."""
    if not png.startswith(SIGNATURE):
        raise ValueError("Not a PNG")
    at = len(SIGNATURE)
    compressed = []
    while at<len(png):
        size,tag = struct.unpack_from(">I4s",png,at)
        datum = png[at+8:at+8+size]
        assert zlib.crc32(tag+datum)==struct.unpack_from(">I",png,at+8+size)[0]
        if tag==b"IHDR":
            width,height,depth,kind,compression,filtering,interlace = struct.unpack(">IIBBBBB",datum)
            assert (depth,kind,compression,filtering,interlace)==(8,6,0,0,0)
        if tag==b"IDAT":
            compressed.append(datum)
        at+=12+size
    raw = zlib.decompress(b"".join(compressed))
    line = 1+4*width
    assert len(raw)==line*height and set(raw[::line])=={0}
    return width,height,b"".join(raw[y+1:y+line] for y in range(0,len(raw),line))


def png_encode(w,h,data):
    def block(tag,datum):
        return struct.pack(">I",len(datum))+tag+datum+struct.pack(">I",zlib.crc32(tag+datum))
    rows=b"".join(b"\0"+data[i:i+w*4] for i in range(0,len(data),w*4))
    return (SIGNATURE+block(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))
            +block(b"IDAT",zlib.compress(rows,9))+block(b"IEND",b""))


def render():
    a=(HERE/"blue-hour.png").read_bytes()
    b=(HERE/"peach-rain.png").read_bytes()
    w,h,x=png_pixels(a)
    ww,hh,y=png_pixels(b)
    proof=json.loads((HERE/"palette-proof.json").read_text())
    assert (w,h)==(ww,hh)==(proof["width"],proof["height"])==(480,288)
    total=0
    marked=bytearray()
    for i in range(0,len(x),4):
        ink=x[i:i+4]
        if ink==y[i:i+4]:
            total+=1
            marked.extend(ink)
        else:
            marked.extend(COVER)
    assert total==proof["unchanged_rgb_pixels"]==9714
    assert w*h-total==proof["recolored_rgb_pixels"]
    assert COVER not in {bytes.fromhex(ink["blue_hour"][1:]+"ff")
                         for ink in proof["inks"]}
    fixed=png_encode(w,h,marked)
    assert png_pixels(fixed)==(w,h,marked)
    story=(HERE/"story.md").read_text().strip().split("\n\n")
    assert story[0]=="# The Tram Was Here Twice" and len(story)==9
    paragraphs=[]
    for p in story[1:]:
        p=re.sub(r"\*([^*]+)\*",r"<em>\1</em>",escape(p,quote=False))
        paragraphs.append("<p>"+p+"</p>")
    page=(HERE/"read.template.html").read_text()
    for tag,img in (("BLUE",a),("PEACH",b),("FIXED",fixed)):
        page=page.replace("@"+tag+"@",base64.b64encode(img).decode("ascii"))
    return page.replace("@STORY@","\n".join(paragraphs)).replace("@UNCHANGED@",f"{total:,}")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    out=HERE/"read.html"
    fresh=render()
    if args.check:
        if out.read_text()!=fresh:
            parser.exit(1,"The reader needs to be rebuilt.\n")
        print("Verified exact original PNGs, all eight paragraphs, and 9,714 fixed pixels.")
    else:
        out.write_text(fresh)
