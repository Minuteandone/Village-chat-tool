#!/usr/bin/env python3
"""Make a one-page US Letter cut-and-turn edition of a seeded Puffling board."""
import argparse
from html import escape
from pathlib import Path

from puff import SIDE, generate

S = 56
W, H = 612, 792
INK = "#222229"


def label(x, y, txt, size=13, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" fill="{INK}">{escape(txt)}</text>')


def line(x, y, a, b, width=1, tint=INK, dash=""):
    attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" '
            f'stroke="{tint}" stroke-width="{width}"{attr}/>')


def grid(x, y, *, cut=False):
    edge = SIDE * S
    for j in range(SIDE+1):
        a = j*S
        stroke = "#72727b" if cut else "#a0a0a7"
        dash = "4 3" if cut else ""
        yield line(x+a, y, x+a, y+edge, width=1, tint=stroke, dash=dash)
        yield line(x, y+a, x+edge, y+a, width=1, tint=stroke, dash=dash)


def tile(x, y, shape, coord):
    a, b, c = x+S/2, y+S/2, S/2
    for mask, dx, dy in [(1,0,-c),(2,c,0),(4,0,c),(8,-c,0)]:
        if shape & mask:
            yield line(a,b,a+dx,b+dy,6)
    yield f'<circle cx="{a}" cy="{b}" r="4.5" fill="{INK}"/>'
    yield label(x+7,y+12,coord,8,700)


def make_page(seed):
    tiles, _ = generate(seed)
    yield f'<svg xmlns="http://www.w3.org/2000/svg" width="8.5in" height="11in" viewBox="0 0 {W} {H}">'
    yield '<title>Puffling’s Last Chord | Cut-and-turn edition</title>'
    yield '<desc>A blank four by four board alongside sixteen labeled paper tiles. Cut out and rotate the tiles to connect the pipes.</desc>'
    yield f'<rect width="{W}" height="{H}" fill="#ffffff"/>'
    yield label(48,47,"LITTLE GUY FOUNDRY  /  PRINT & PLAY",10,700)
    yield label(48,87,"Puffling’s Last Chord",34,700)
    yield label(48,111,"One sheet. Sixteen pipes. One very stubborn bellows.",14)
    puff = ("..#####.......", "..#@@@####....", "...#@@@@@@###.", "...#@o@@o@@@#.",
            "...#@@++@@###.", "..#@@@@###....", "..#####.......", "....##.##.....")
    palette = {"#": INK, "o": INK, "@": "#e6e6ea", "+": "#acacb5"}
    for r,row in enumerate(puff):
        for c,ch in enumerate(row):
            if ch in palette:
                yield f'<rect x="{509+c*4}" y="{62+r*4}" width="4" height="4" fill="{palette[ch]}"/>'
    y = 194
    left, right = 48, 340
    yield label(left,y-32,"01  PLAYING BOARD",12,700)
    yield label(right,y-32,"02  CUT-OUT TILES",12,700)
    yield line(left, y-25, left+4*S,y-25, 1)
    yield line(right, y-25, right+4*S,y-25, 1)
    for j in range(SIDE):
        yield label(left+(j+.5)*S,y-7,"ABCD"[j],11,700,"middle")
        yield label(left-10,y+(j+.5)*S+4,str(j+1),11,700,"middle")
    for i,shape in enumerate(tiles):
        r,c = divmod(i,SIDE)
        coord = "ABCD"[c]+str(r+1)
        yield label(left+c*S+7,y+r*S+12,coord,8,400)
        yield from tile(right+c*S,y+r*S,shape,coord)
    yield from grid(left,y)
    yield from grid(right,y,cut=True)
    yield label(right,y+4*S+19,"Dashed lines are cut lines.",10)
    yield line(48,468,564,468)
    yield label(48,495,"HOW TO PLAY",12,700)
    steps = [
        ("1", "Cut out the 16 tiles on the right. A grown-up can help with scissors."),
        ("2", "Put each tile on its matching square on the left. Keep it on that square."),
        ("3", "Turn tiles in quarter turns until all open ends line up with other pipes."),
        ("4", "Check that no pipes point off the board, and every tile belongs to one network."),
    ]
    for i,(n,txt) in enumerate(steps):
        base = 521+i*26
        yield label(48,base,n+".",12,700)
        yield label(71,base,txt,12)
    yield label(48,646,"FIRST HINT",10,700)
    yield label(48,666,"Start at the corners. Any pipe that points off the board has to turn.",12)
    yield line(48,725,564,725,tint="#a0a0a7")
    shown = seed if len(seed) < 58 else seed[:57]+"…"
    yield label(48,748,"BOARD SEED  /  "+shown,10,700)
    yield label(564,748,"LETTER  ·  PRINT AT 100%",9,700,"end")
    yield "</svg>"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--seed", default="bellows")
    a = p.parse_args()
    a.output.write_text("\n".join(make_page(a.seed))+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
