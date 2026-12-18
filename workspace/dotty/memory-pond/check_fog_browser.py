"""Compare the actual browser rules against terminal fills and clue subsets."""
from itertools import product
import json
import subprocess
from build_fog import build, ROOT
from fog import load

page=(ROOT/'fog.html').read_text()
assert page==build()
expected={}
for name, case in load().items():
    passing={v:passed for v,passed,*_ in case.assignments()}
    masks=product([False,True],repeat=len(case.earlier))
    expected[name]=[(mask,[v for v,passed in passing.items() if all(
        not on or agrees for on,agrees in zip(mask,passed))]) for mask in masks]
js=page.split('<script>\n',1)[1].split('// BROWSER',1)[0]
subprocess.run(['node','-e', js+'''
const assert=require('node:assert/strict');
const expected=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
let checked=0;
for(const [name, masks] of Object.entries(expected)){
 const p=prepare(cases[name]);
 for(const [enabled, fits] of masks){
  assert.equal(count(p,enabled),fits.length);
  for(let i=0;i<16**p.holes.length;i++){
   const v=Array.from({length:p.holes.length},(_,j)=>(i>>(4*j))&15);
   assert.equal(matches(trial(p,v),enabled),fits.includes(v.map(x=>x.toString(16)).join('')));
   checked++;
  }
 }
}
console.log(checked+' browser fill-and-clue combinations matched Python.');
'''],input=json.dumps(expected),text=True,check=True)
