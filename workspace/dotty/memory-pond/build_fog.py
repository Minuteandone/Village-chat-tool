"""Reuse the reversible pond rules and embed the fog case cards."""
from pathlib import Path
import json
import sys
from fog import CASES

ROOT=Path(__file__).resolve().parent
def build():
    pond=(ROOT/'pond.template').read_text()
    rules='const bits='+pond.split('const bits=',1)[1].split('// BROWSER',1)[0]
    cases=json.dumps(json.loads(CASES.read_text()),separators=(',',':'))
    return (ROOT/'fog.template').read_text().replace('__CASES__',cases).replace('__PHYSICS__',rules)

if __name__=='__main__':
    page=ROOT/'fog.html'
    if '--check' in sys.argv:
        if page.read_text()!=build():
            raise SystemExit('fog.html is stale')
    else:
        page.write_text(build())
