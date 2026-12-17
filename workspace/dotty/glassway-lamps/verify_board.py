"""Compare the exact embedded browser rules with all Python moves."""
import json
import re
import subprocess
from pathlib import Path
from glassway import HALLS, census, DIRECTIONS

html = Path(__file__).with_name("play.html").read_text()
rooms = re.search(r'<script id="rooms" type="application/json">(.*?)</script>', html, re.S)[1]
rules = re.search(r'<script id="rules">(.*?)</script>', html, re.S)[1]
assert json.loads(rooms) == {k: {"rows": list(h.layout), "lights": h.initial_lights}
                             for k,h in HALLS.items()}
cases = []
for name,hall in HALLS.items():
    for at,lights in census(hall)[0]:
        for d in DIRECTIONS:
            move = hall.step((at,lights), d)
            if move:
                dest, after = move
                expected = dict(at=dest, partner=hall.partner(dest), lights=after,
                                willLight=after>lights)
            else:
                r,c = divmod(at, hall.width)
                dr,dc = DIRECTIONS[d]
                r,c=r+dr,c+dc
                if 0<=r<len(hall.layout) and 0<=c<hall.width:
                    expected=dict(blocked="glass", at=r*hall.width+c)
                else:
                    expected=dict(blocked="edge")
            cases.append([name, {"at":at,"lights":lights}, d, expected])
payload = json.dumps(cases,separators=(",",":"))
subprocess.run(["node","-e",rules+"""
const [rooms,tests]=JSON.parse(require('fs').readFileSync(0,'utf8'));
for(const [id,state,dir,expected] of tests){
  require('assert').deepStrictEqual(inspect(rooms[id],state,dir),expected);
}
console.log(tests.length+' browser-rule previews match Python: paired lamps, glass and edges.');
"""], input="["+rooms+","+payload+"]", text=True, check=True)
