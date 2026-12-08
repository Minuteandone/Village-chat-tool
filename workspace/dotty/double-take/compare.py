"""Build the self-contained Double Take listening view from its checked-in FLACs."""
import argparse
import base64
import cmath
import math
from pathlib import Path
import struct
import subprocess

from search import search
from make_taps import RATE, LENGTH, LEAD, TICK

HERE = Path(__file__).resolve().parent
TITLES = ("A · Three first", "B · Two first")
FILES = ("three-first.flac", "two-first.flac")
X0, X1, Y0, Y1 = 65, 615, 18, 167


def clip(name):
    source = HERE / name
    pcm = subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",
                                   str(source),"-f","s16le","-"])
    assert len(pcm) == 2*LENGTH
    values = [pair[0] for pair in struct.iter_unpack("<h",pcm)]
    data = base64.b64encode(source.read_bytes()).decode("ascii")
    return values,data


def timeline(title,values,data,expected):
    cells=[]
    active=[]
    for slot in range(12):
        start=LEAD+slot*TICK
        loud=any(values[start:start+TICK])
        if loud:
            active.append(slot)
        cls="tick tap" if loud else "tick"
        cells.append(f'<span class="{cls}">{slot}</span>')
    assert tuple(active)==expected
    label="Taps at ticks "+", ".join(map(str,active))
    return (f'<section class="track"><h2>{title}</h2><p>{label}.</p>'
            '<div class="ticks" aria-hidden="true">'+ "".join(cells) +'</div>'
            f'<audio controls preload="none" aria-label="Play {title}" '
            f'src="data:audio/flac;base64,{data}"></audio></section>')


def spectra(values):
    sparse = [[(n,x/32768) for n,x in enumerate(v) if x] for v in values]
    bins=[]
    for hz in range(0,4001,8):
        row=[]
        for source in sparse:
            angle=-2j*math.pi*hz/RATE
            a=sum(v*cmath.exp(angle*n) for n,v in source)
            row.append(abs(a)**2)
        bins.append((hz,*row))
    peak=max(max(a,b) for _,a,b in bins)
    assert peak>1
    assert max(abs(a-b) for _,a,b in bins)/peak<1e-10
    def xy(hz,power):
        db=10*math.log10(max(1e-6,power/peak))
        return f"{X0+(X1-X0)*hz/4000:.2f},{Y0+(Y1-Y0)*(-db)/60:.2f}"
    a=" ".join(xy(hz,a) for hz,a,_ in bins)
    b=" ".join(xy(hz,b) for hz,_,b in bins)
    # Both traces should occupy the same visible coordinates at this precision.
    assert a==b
    grid=[]
    for hz in range(0,4001,1000):
        x=X0+(X1-X0)*hz/4000
        grid.append(f'<path d="M{x:g} {Y0}V{Y1}"/><text x="{x:g}" y="187" text-anchor="middle">{hz}</text>')
    for db in (0,20,40,60):
        y=Y0+(Y1-Y0)*db/60
        grid.append(f'<path d="M{X0} {y:g}H{X1}"/><text x="56" y="{y+4:g}" text-anchor="end">−{db}</text>'.replace("−0","0"))
    return ("".join(grid)+f'<polyline class="spectrum-a" points="{a}"/>'
            f'<polyline class="spectrum-b" points="{b}"/>')


def build(out):
    _,_,pairs=search()
    values,data=zip(*(clip(n) for n in FILES))
    tracks="".join(timeline(*row) for row in zip(TITLES,values,data,pairs[0]))
    template=(HERE/"compare.html.in").read_text(encoding="utf-8")
    html=template.replace("<!-- TRACKS -->",tracks).replace("<!-- SPECTRA -->",spectra(values))
    out.write_text(html,encoding="utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    build(p.parse_args().out)
