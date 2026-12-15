"""Generate an offline two-deck timeline for the synthetic WAV example."""
from argparse import ArgumentParser
from base64 import b64encode
from fractions import Fraction
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
MODES=(("file-rate","A · At each WAV’s rate"),("48k-hypothesis","B · Under a 48 kHz hypothesis"))


def percent(part,whole):
    # Exact terminating percentages for the known example.
    val=Fraction(part*100,whole)
    assert val.denominator in (1,2,4,5,10,20,25,50,100)
    return f"{float(val):g}%"


def build():
    data=json.loads((HERE/"demo.json").read_text())
    frames,rate=data["preview_frames"],data["preview_sample_rate"]
    decks=[]
    for key,title in MODES:
        rows=data["mixes"][key]["clips"]
        tracks=[];legend=[]
        for name in ("wood","glass","reed"):
            i,n=(rows[name][f] for f in ("first_sample","frames"))
            assert 0<=i<i+n<=frames
            before,span=percent(i,frames),percent(n,frames)
            tracks.append(f'<div class="track"><span class="clip {name}" style="--begin:{before};--length:{span}"></span></div>')
            legend.append(f'<li><i class="{name}" aria-hidden="true"></i>{name.title()}: {i/rate:g} s</li>')
        source="data:audio/mpeg;base64,"+b64encode((HERE/(key+".mp3")).read_bytes()).decode("ascii")
        decks.append(f'<section class="deck" aria-labelledby="t-{key}"><h2 id="t-{key}">{title}</h2>'
                     f'<div class="chart" aria-hidden="true">{"".join(tracks)}'
                     f'<i class="cursor" id="cursor-{key}"></i></div>'
                     '<div class="scale" aria-hidden="true"><span>0 s</span><span>1.25 s</span></div>'
                     f'<ul class="key">{"".join(legend)}</ul>'
                     f'<audio id="{key}" controls preload="metadata" aria-labelledby="t-{key}" src="{source}"></audio>'
                     '</section>')
    return (HERE/"timeline.template").read_text().replace("@DECKS@","\n".join(decks)).replace("@SECONDS@",str(frames/rate)).encode()


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    out=HERE/"listen.html"
    data=build()
    if p.parse_args().check:
        if out.read_bytes()!=data:
            raise SystemExit("Rebuild the Wave Cue timeline.")
        print("Wave Cue timeline reproduced exactly.")
    else:
        out.write_bytes(data)
