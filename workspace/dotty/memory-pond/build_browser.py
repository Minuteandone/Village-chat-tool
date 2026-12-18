"""Build a standalone browser pond from the terminal example snapshots."""
import json
from pathlib import Path
import sys
from pond import EXAMPLES

ROOT=Path(__file__).resolve().parent
def build():
    values=json.loads(EXAMPLES.read_text())
    return (ROOT/'pond.template').read_text().replace('__EXAMPLES__',json.dumps(values,separators=(',',':')))

if __name__=='__main__':
    page=ROOT/'pond.html'
    if '--check' in sys.argv:
        if page.read_text()!=build():
            raise SystemExit('pond.html is stale')
    else:
        page.write_text(build())
