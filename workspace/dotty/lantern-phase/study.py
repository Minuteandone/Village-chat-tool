"""Paint a lantern, then test two origins for its 4x4 dither screen."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from struct import pack
from zlib import compress
from image_tools import decode_png
from raster_core import png_chunk
from studio import Canvas

W=56
H=56
BAYER=((0,8,2,10),(12,4,14,6),(3,11,1,9),(15,7,13,5))
BLACK=(27,37,45,255)
GOLD=(255,214,144,255)
PINK=(237,113,154,255)


def gray(n):
    return "#"+f"{n:02x}"*3


def drawing():
    c=Canvas(W,H,gray(0),quality=1)
    c.configure(name="Light halo")
    for radius,value in zip(range(24,3,-2),[10,17,24,33,45,60,78,99,125,153,184]):
        c.ellipse((28-radius,30-radius,28+radius,30+radius),gray(value))
    c.add_layer("Iron loop and frame")
    c.ellipse((23,4,33,16),None,outline=gray(212),width=2)
    c.polygon([(21,12),(35,12),(43,21),(40,43),(34,47),(21,47),(16,42),(13,21)],gray(29))
    c.polygon([(22,14),(34,14),(41,22),(38,41),(33,45),(22,45),(18,41),(15,22)],gray(115))
    c.add_layer("Paper sides, flame and ribs")
    c.polygon([(20,22),(36,22),(34,42),(21,42)],gray(194))
    c.polygon([(35,23),(39,24),(37,39),(34,41)],gray(139))
    c.polygon([(16,23),(19,23),(20,41),(18,39)],gray(104))
    c.ellipse((22,27,34,39),gray(216))
    c.ellipse((24,29,32,38),gray(243))
    c.polygon([(26,34),(30,24),(31,33),(29,38),(26,38)],gray(255))
    c.stroke([(20,21),(21,42)],gray(26),width=1)
    c.stroke([(36,22),(34,42)],gray(32),width=1)
    c.stroke([(15,21),(40,21)],gray(40),width=2)
    c.stroke([(18,42),(36,42)],gray(40),width=2)
    c.stroke([(22,15),(32,15)],gray(231),width=1)
    return c


def binary(mask,dx=0,dy=0,attached=False):
    x0=0 if attached else dx
    y0=0 if attached else dy
    return bytes(v>=8+16*BAYER[(i//W+y0)%4][(i%W+x0)%4] for i,v in enumerate(mask))


def oracle(mask,dx,dy):
    quad=((0,2),(3,1))
    result=[]
    for i,v in enumerate(mask):
        y,x=divmod(i,W)
        x=(x+dx)%4
        y=(y+dy)%4
        # Compare against the rank derived from two nested 2x2 screens.
        rank=4*quad[y&1][x&1]+quad[y>>1][x>>1]
        result.append(int(v/16+.5)>rank)
    return bytes(result)


def write_png(path,w,h,rgba):
    rows=b"".join(b"\0"+rgba[i*w*4:(i+1)*w*4] for i in range(h))
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+png_chunk(b"IHDR",pack(">IIBBBBB",w,h,8,6,0,0,0))
                     +png_chunk(b"IDAT",compress(rows,9))+png_chunk(b"IEND",b""))
    assert decode_png(path)==(w,h,rgba)


def display(bits):
    return b"".join(bytes(GOLD if on else BLACK) for on in bits)


def study(out):
    out.mkdir(parents=True,exist_ok=True)
    c=drawing()
    c.save(out/"lantern.gpaint")
    reopened=Canvas.load(out/"lantern.gpaint")
    rgba=reopened.render()
    assert rgba==c.render()
    png=out/"lantern-gray.png"
    reopened.export(png)
    assert decode_png(png)==(W,H,rgba)
    assert all(rgba[i]==rgba[i+1]==rgba[i+2] and rgba[i+3]==255 for i in range(0,len(rgba),4))
    mask=rgba[::4]
    assert len(set(mask))>17
    base=binary(mask)
    variants={}
    for dy in range(4):
        for dx in range(4):
            bits=binary(mask,dx,dy)
            variants[(dx,dy)]=bits
    assert len(set(variants.values()))==16
    samples=0
    for dy in range(-7,8):
        for dx in range(-7,8):
            fixed=binary(mask,dx,dy)
            assert fixed==oracle(mask,dx,dy)==variants[(dx%4,dy%4)]
            assert binary(mask,dx,dy,attached=True)==base
            assert (fixed==base)==(dx%4==dy%4==0)
            samples+=len(mask)
    first=variants[(1,0)]
    changed=sum(a!=b for a,b in zip(base,first))
    write_png(out/"at-origin.png",W,H,display(base))
    write_png(out/"one-pixel-right.png",W,H,display(first))
    write_png(out/"difference.png",W,H,b"".join(bytes(PINK if a!=b else GOLD if a else BLACK)
                                                 for a,b in zip(base,first)))
    (out/"phases.json").write_text(json.dumps(dict(width=W,height=H,mask_sha256=sha256(mask).hexdigest(),
        compared_positions=225,first_step_changed=changed,
        phases=[dict(dx=dx,dy=dy,lit=sum(bits),changed=sum(a!=b for a,b in zip(base,bits)))
                for (dx,dy),bits in variants.items()]),indent=2)+"\n")
    print(f"{samples:,} independent pixel comparisons; sixteen phases; one step changes {changed} pixels.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    study(p.parse_args().out)
