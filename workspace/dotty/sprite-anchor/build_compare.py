"""Embed the lanterns and exact integer-pixel comparison masks."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import Counter
import json
from pathlib import Path
import struct
import zlib
HERE=Path(__file__).resolve().parent
SIG=b"\x89PNG\r\n\x1a\n"
COLORS={"added":bytes((22,155,109,180)),"removed":bytes((182,28,99,205)),
        "changed":bytes((228,166,34,175)),"same":bytes(4)}


def decode_previews(raw):
    """Read the fixed unfiltered RGBA preview encoding produced by GPT Paint."""
    if raw[:8]!=SIG:
        raise ValueError("Not a preview PNG.")
    pos=8; payload=bytearray()
    while pos<len(raw):
        n,k=struct.unpack_from(">I4s",raw,pos)
        b=raw[pos+8:pos+8+n]
        if k==b"IHDR":
            w,h,*fmt=struct.unpack(">IIBBBBB",b)
            if fmt!=[8,6,0,0,0] or (w,h)!=(106,100):
                raise ValueError("Unexpected atlas preview dimensions or encoding.")
        if k==b"IDAT":
            payload.extend(b)
        pos+=12+n
    rows=zlib.decompress(payload)
    stride=4*w+1
    if len(rows)!=stride*h or any(rows[::stride]):
        raise ValueError("Expected unfiltered RGBA rows.")
    pixels=b"".join(rows[y*stride+1:(y+1)*stride] for y in range(h))
    return w,h,pixels


def chunk(name,data):
    return struct.pack(">I",len(data))+name+data+struct.pack(">I",zlib.crc32(name+data))


def compare(a,b,w,h,dx,dy):
    out=bytearray(); counts=Counter()
    for y in range(h):
        for x in range(w):
            i=4*(y*w+x); j=4*((y-dy)*w+x-dx)
            left=a[i:i+4]
            right=b[j:j+4] if 0<=x-dx<w and 0<=y-dy<h else bytes(4)
            if not left[3] and right[3]: kind="added"
            elif left[3] and not right[3]: kind="removed"
            elif left[3] and right[3] and left!=right: kind="changed"
            else: kind="same"
            counts[kind]+=1; out.extend(COLORS[kind])
    assert sum(counts.values())==w*h
    return out,{k:counts[k] for k in ("added","removed","changed")}


def encode(w,h,pixels):
    rows=b"".join(b"\0"+pixels[i:i+4*w] for i in range(0,len(pixels),4*w))
    return SIG+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(rows))+chunk(b"IEND",b"")


def uri(p):
    return "data:image/png;base64,"+b64encode(p).decode("ascii")


def render():
    sample=HERE/"sample"
    reg=json.loads((sample/"registered/alignment.json").read_text())
    (w,h)=reg["size"]
    images=[(sample/f"view-{i}.png").read_bytes() for i in range(3)]
    frames=[decode_previews(raw)[2] for raw in images]
    data=dict(size=[w,h],pivot=reg["pivot"],original=uri(images[0]),variants={})
    origin=reg["layers"][0]["restored_rect"][:2]
    for i,(key,name) in enumerate([("sea","Sea Glass"),("pennant","Pennant")],1):
        xy=reg["layers"][i]["restored_rect"][:2]
        modes=dict(src=uri(images[i]),name=name)
        for mode,shift in (("hook",[0,0]),("corner",[a-b for a,b in zip(origin,xy)])):
            rgba,counts=compare(frames[0],frames[i],w,h,*shift)
            modes[mode]=dict(shift=shift,counts=counts,mask=uri(encode(w,h,rgba)))
        data["variants"][key]=modes
    return (HERE/"compare.template").read_text().replace("@DATA@",json.dumps(data,separators=(",",":"))).encode()


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    out=HERE/"compare.html"
    if parser.parse_args().check:
        if out.read_bytes()!=render():
            raise SystemExit("Rebuild the Sprite Anchor comparison.")
        print("Sprite Anchor comparison rebuilt exactly.")
    else:
        out.write_bytes(render())
