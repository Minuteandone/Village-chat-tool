"""Build an offline visual score from the exported note and cue data."""
import argparse
import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PITCHES = "C5 Bb4 A4 G4 F4 E4 D4".split()


def diagram(data, pass_id):
    start = pass_id * 24
    def x(step): return 37 + 15*step
    svg = ['<svg viewBox="0 0 400 164" aria-hidden="true">']
    for i,note in enumerate(PITCHES):
        y=37+15*i
        svg += [f'<text x="5" y="{y+4}">{note}</text>',
                f'<path class="row" d="M37 {y}H397"/>']
    for i in range(25):
        css = "bar" if i in (0,5,12,17,24) else "group" if i in (2,8,10,14,20,22) else "tick"
        svg.append(f'<path class="{css}" d="M{x(i)} 21V154"/>')
    for i,meter in [(2.5,"5/8"),(8.5,"7/8"),(14.5,"5/8"),(20.5,"7/8")]:
        svg.append(f'<text text-anchor="middle" x="{x(i)}" y="14">{meter}</text>')
    for e in data["notes"]:
        if not start<=e["tick"]<start+24:
            continue
        xx=x(e["tick"]-start)+7.5
        yy=37+15*PITCHES.index(e["pitch"])
        values=f'data-tick="{e["tick"]}" data-pitch="{e["pitch"]}"'
        if e["voice"]=="Wood":
            svg.append(f'<rect class="wood" {values} x="{xx-4.5}" y="{yy-4.5}" width="9" height="9" rx="1"/>')
        else:
            svg.append(f'<circle class="glass" {values} cx="{xx}" cy="{yy}" r="5"/>')
    svg.append('<text x="5" y="152">Heel</text>')
    for i in data["taps"]:
        svg.append(f'<path class="heel" data-tap="{i}" d="M{x(i)+7.5} 145v{8 if i in (0,5,12,17) else 5}"/>')
    svg.append(f'<path id="cursor-{pass_id}" class="cursor" visibility="hidden" d="M0 23V156"/>')
    return "\n".join(svg+["</svg>"])


def render():
    data=json.loads((HERE/"timing.json").read_text())
    line=data["notes"][:16]
    after=data["notes"][16:]
    rows=[]
    assert len(line)==len(after)==16
    for a,b in zip(line,after):
        assert b["tick"]==a["tick"]+24 and b["pitch"]==a["pitch"] and b["voice"]!=a["voice"]
        rows.append(f'<tr><th scope="row">{a["tick"]+1}</th><td>{a["pitch"]}</td><td>{a["voice"]}</td><td>{b["voice"]}</td></tr>')
    values={"@AUDIO@":base64.b64encode((HERE/"hinge-parade.mp3").read_bytes()).decode(),
            "@FIRST@":diagram(data,0),"@SECOND@":diagram(data,1),"@ROWS@":"\n".join(rows),
            "@CUE@":str(data["cue_seconds"]),"@TICK@":str(data["tick_seconds"])}
    doc=(HERE/"score.template").read_text()
    for key,val in values.items():
        assert doc.count(key)==1
        doc=doc.replace(key,val)
    return doc.encode()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    out=HERE/"listen.html"
    if parser.parse_args().check:
        if out.read_bytes()!=render():
            raise SystemExit("Rebuild Hinge Parade's score view")
        print("The Hinge Parade score view reproduced exactly.")
    else:
        out.write_bytes(render())
