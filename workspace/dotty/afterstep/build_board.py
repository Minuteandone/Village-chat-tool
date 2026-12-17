"""Build the standalone board from the terminal room data."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check', action='store_true')
args = parser.parse_args()
base = Path(__file__).resolve().parent
rooms = json.loads((base / 'rooms.json').read_text())
html = (base / 'play.template').read_text().replace('__ROOMS__', json.dumps(rooms, separators=(',', ':')))
target = base / 'play.html'
if args.check:
    if target.read_bytes() != html.encode():
        raise SystemExit('Afterstep board is out of date.')
else:
    target.write_text(html)
