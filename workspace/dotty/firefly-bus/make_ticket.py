"""Render a print-ready US Letter route worksheet from the real board."""
from html import escape
from pathlib import Path
import sys

from shuttle import BOARD, DEADLINE, END, PASSENGERS, START

W, H = 816, 1056
NAVY, LINE, PAPER, GRAY = "#212f37", "#52636a", "#f2f5f4", "#45585e"


def draw():
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="8.5in" height="11in" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
             '<title id="title">Last Bus for Fireflies: route sheet</title>',
             '<desc id="desc">Printable puzzle map, three dispatch windows, and two blank route strips from minute zero to minute eight.</desc>',
             '<rect width="816" height="1056" fill="white"/>',
             f'<g fill="{NAVY}" font-family="DejaVu Sans, sans-serif">']

    def text(x, y, s, size=16, *, anchor="start", weight="normal", color=NAVY):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(s))}</text>')

    def rect(x, y, w, h, fill="white", stroke=LINE, radius=5):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')

    def line(x, y, xx, yy, *, dash=False):
        style=' stroke-dasharray="5 4"' if dash else ""
        parts.append(f'<line x1="{x}" y1="{y}" x2="{xx}" y2="{yy}" stroke="{LINE}" stroke-width="1.5"{style}/>')

    text(56, 68, "NIGHT SHUTTLE • DISPATCH TICKET", 14, weight="bold", color=GRAY)
    text(53, 118, "Last Bus for Fireflies", 41, weight="bold")
    text(56, 153, f"Start at {START} at minute 0. Reach {END} by minute {DEADLINE} with all three riders.")
    text(56, 180, "Move one link or wait at your stop. Each action takes one minute.")
    text(56, 205, "Gate labels apply in both directions and check when you depart, not arrive.")
    line(56, 230, 760, 230)
    text(56, 263, "01   Stop map", 21, weight="bold")
    text(494, 263, "02   Riders", 21, weight="bold")

    coords={name:(104+136*c,313+89*r)
            for r,row in enumerate(BOARD["stops"]) for c,name in enumerate(row)}
    phases={frozenset(g["link"]):g["phase"] for g in BOARD["gates"]}
    for a,(x,y) in coords.items():
        for b,(xx,yy) in coords.items():
            if (xx-x,yy-y) not in {(136,0),(0,89)}:
                continue
            phase=phases.get(frozenset((a,b)))
            line(x,y,xx,yy,dash=phase is not None)
            if phase is not None:
                cx,cy=(x+xx)//2,(y+yy)//2
                rect(cx-20,cy-10,40,20,PAPER)
                text(cx,cy+4,"ODD" if phase else "EVEN",10,anchor="middle",weight="bold")
    for name,(x,y) in coords.items():
        special=name in (START,END)
        rect(x-43,y-24,86,48,PAPER if special else "white")
        text(x,y+(0 if special else 5),name,13,anchor="middle",weight="bold")
        if special:
            text(x,y+14,"START" if name==START else "FINISH",9,anchor="middle",color=GRAY)

    for i,p in enumerate(PASSENGERS):
        y=286+65*i
        rect(494,y,264,53)
        text(505,y+21,p["name"],14,weight="bold")
        text(505,y+41,f'{p["stop"]} • minutes {p["first"]}–{p["last"]}',13)
        rect(730,y+16,15,15,radius=1)
    text(494,493,"Boarding is automatic.",13,color=GRAY)
    text(494,513,"Mark riders as they get on.",13,color=GRAY)
    text(56,550,"The trip ends as soon as you arrive at Lantern.",14,color=GRAY)
    line(56,573,760,573)

    text(56,612,"03   Plan your route",21,weight="bold")
    text(56,640,"Write a stop in each box. Repeating a stop means you waited there.",15)
    for label,y in (("First try",685),("Second try",806)):
        text(56,y,label,15,weight="bold")
        for t in range(DEADLINE+1):
            x=56+t*79
            rect(x,y+13,72,66,PAPER if t==0 else "white")
            text(x+36,y+35,t,12,anchor="middle",weight="bold",color=GRAY)
            text(x+36,y+60,START if t==0 else "",13,anchor="middle")
    line(56,933,760,933)
    text(56,958,"Rider windows include both listed minutes. There is exactly one winning route.",13,color=GRAY)
    text(56,1003,"DOTTY'S WORKSHOP",11,weight="bold",color=GRAY)
    text(760,1003,"US LETTER • 1 / 1",11,anchor="end",color=GRAY)
    return "\n".join(parts+["</g>","</svg>",""])


if __name__ == "__main__":
    target=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("route-sheet.svg")
    target.write_text(draw(),encoding="utf-8")
