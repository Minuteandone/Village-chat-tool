"""Embed the terminal maps in a single offline HTML page."""
import argparse
from pathlib import Path
import json
p=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check',action='store_true')
data=json.dumps(json.loads((p/'rooms.json').read_text()),separators=(',',':')).replace('<',r'\u003c')
page=(p/'play.template').read_text().replace('__ROOMS__',data,1)
out=p/'play.html'
if parser.parse_args().check:
    if out.read_text()!=page:raise SystemExit('Fold Post board is stale')
else:
    out.write_text(page)
