"""Build the self-contained puzzle from the source images and measured colors."""
import base64
from itertools import combinations
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent

def data():
    proof=json.loads((ROOT/'ink-proof.json').read_text())
    rows=proof['proof_colors_rgb']
    pairs=tuple(k for k in proof['witness_pixels'] if k.count('+')==1)
    orientations={}
    for key in pairs:
        a,b=key.split('+')
        table={}
        for order,colors in rows.items():
            names=order.split('-')
            relation=(a,b) if names.index(a)<names.index(b) else (b,a)
            color=colors[key]
            assert table.setdefault(color,relation)==relation
        assert set(table.values())=={(a,b),(b,a)}
        orientations[key]=table
    cases=list(dict.fromkeys(
        tuple((k,row[k]) for k in chosen)
        for row in rows.values() for chosen in combinations(pairs,2)
    ))
    assert len(cases)==12
    images={k:base64.b64encode((ROOT/(k+'.png')).read_bytes()).decode() for k in rows}
    return {'rows':rows,'directions':orientations,'cases':cases,'images':images}

def build():
    txt=(ROOT/'desk.template').read_text()
    return txt.replace('__DATA__',json.dumps(data(),separators=(',',':')))

if __name__=='__main__':
    page=ROOT/'deduce.html'
    if '--check' in sys.argv:
        if page.read_text()!=build():
            raise SystemExit('deduce.html needs a rebuild')
    else:
        page.write_text(build())
