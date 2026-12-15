"""Build a standalone view of the turnstile puzzle."""
import argparse
import json
from pathlib import Path
from puzzle import SIDE,START,EXIT,SEALS,HALLS,GATES,ROOMS,position

HERE=Path(__file__).resolve().parent


def point(room):
    y,x=position(room)
    return 42+86*x,42+86*y


def map_svg():
    svg=[]
    for u,v in HALLS:
        x,y=point(u)
        xx,yy=point(v)
        svg.append(f'<path class="hall" d="M{x} {y}L{xx} {yy}"/>')
    for i,(u,v) in enumerate(GATES):
        x,y=point(u)
        xx,yy=point(v)
        xm,ym=(x+xx)//2,(y+yy)//2
        angle=0 if xx>x else 180 if xx<x else 90 if yy>y else -90
        svg.append(f'<path class="rail" d="M{x} {y}L{xx} {yy}"/>')
        svg.append(f'<g id="gate-{i}" class="gate" transform="translate({xm} {ym}) rotate({angle})">'
                   '<path d="M-15 0H11M4 -6L12 0L4 6"/></g>')
    for room in ROOMS:
        x,y=point(room)
        note="START" if room==START else "EXIT" if room==EXIT else ""
        svg.append(f'<g id="room-{room}" class="room"><circle cx="{x}" cy="{y}" r="21"/>'
                   f'<text x="{x}" y="{y+5}">{room}</text>')
        if note:
            svg.append(f'<text class="label" x="{x}" y="{y+34}">{note}</text>')
        if room in SEALS:
            svg.append(f'<path id="seal-{room}" class="seal" d="M{x+17} {y-21}l6 6l-6 6l-6 -6z"/>')
        svg.append("</g>")
    return "\n".join(svg)


def render():
    p=(HERE/"board.template").read_text()
    vals={"@MAP@":map_svg(),"@MODEL@":json.dumps(dict(side=SIDE,start=START,exit=EXIT,seals=SEALS,
                                                        halls=HALLS,gates=GATES,rooms=ROOMS),separators=(",",":"))}
    for key,value in vals.items():
        assert p.count(key)==1
        p=p.replace(key,value)
    return p.encode()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    target=HERE/"play.html"
    if parser.parse_args().check:
        if target.read_bytes()!=render():
            raise SystemExit("Rebuild the Turn Back Before Closing board.")
        print("Turn Back Before Closing board reproduced exactly.")
    else:
        target.write_bytes(render())
