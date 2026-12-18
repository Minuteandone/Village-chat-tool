"""Compare every browser path with the terminal model."""
import itertools
import json
from pathlib import Path
import subprocess
from puzzle import Room, DIRECTIONS, DATA

here = Path(__file__).resolve().parent
page = (here / 'play.html').read_text()
template = (here / 'board.html.in').read_text()
maps = json.loads(DATA.read_text())
assert page == template.replace('__ROOMS__', json.dumps(maps, separators=(',', ':')))
code = page.split('<script>', 1)[1].split('// BROWSER', 1)[0]
cases = [(name, pair, d, r.trace(pair, d))
         for name, rows in maps.items() for r in [Room(tuple(rows))]
         for pair in itertools.permutations(r.cells, 2) for d in DIRECTIONS]
subprocess.run(['node', '-e', code + """
const assert=require('node:assert/strict');
const cases=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
for (const [room, pair, d, expected] of cases)
  assert.deepEqual(trace(rooms[room], pair, d), expected);
console.log(cases.length + ' browser paths matched');
"""], input=json.dumps(cases), text=True, check=True)
