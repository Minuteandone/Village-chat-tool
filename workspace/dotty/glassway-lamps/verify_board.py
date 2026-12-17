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
pairs = []
for name, hall in HALLS.items():
    w, h = hall.width, len(hall.layout)
    for mask in range(1 << (w*h//2)):
        for i in range(w*h//2):
            r,c = divmod(i,w)
            answer = dict(a=i,b=(h-1-r)*w+(w-1-c),on=bool(mask >> i & 1))
            pairs.append([name,mask,i,answer])
subprocess.run(["node","-e",rules+"""
const [rooms,tests,pairs]=JSON.parse(require('fs').readFileSync(0,'utf8'));
for(const [id,state,dir,expected] of tests){
  require('assert').deepStrictEqual(inspect(rooms[id],state,dir),expected);
}
for(const [id,mask,i,expected] of pairs){
  require('assert').deepStrictEqual(tracePair(rooms[id],mask,i),expected);
}
console.log(pairs.length+' lamp-pair inspections match Python (including unreachable masks).');
console.log(tests.length+' browser-rule previews match Python: paired lamps, glass and edges.');
"""], input="["+rooms+","+payload+","+json.dumps(pairs,separators=(",",":"))+"]", text=True, check=True)
