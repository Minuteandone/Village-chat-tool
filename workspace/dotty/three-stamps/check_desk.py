"""Compare color-based answers against independent ordering comparisons."""
import base64
import json
from pathlib import Path
import subprocess
from build_desk import ROOT, build, data

page=(ROOT/'deduce.html').read_text()
assert page==build()
d=data()
for key, content in d['images'].items():
    assert base64.b64decode(content, validate=True)==(ROOT/(key+'.png')).read_bytes()
expected=[]
for case in d['cases']:
    expected.append([k for k in d['rows'] if all(
        k.split('-').index(a)<k.split('-').index(b)
        for key,color in case for a,b in [d['directions'][key][color]]
    )])
assert sorted(map(len,expected))==[1]*6+[2]*6
js=page.split('<script>\n',1)[1].split('// BROWSER',1)[0]
subprocess.run(['node','-e',js+'''
const assert=require('node:assert/strict');
const expected=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
let tested=0;
for(const [i,clues] of data.cases.entries()){
 assert.deepEqual(fit(clues),expected[i]);
 for(let mask=0;mask<2**keys.length;mask++){
   const selected=keys.filter((_,j)=>mask&(1<<j)), actual=grade(selected,clues);
   assert.deepEqual(actual.missing,expected[i].filter(k=>!selected.includes(k)));
   assert.deepEqual(actual.extra,selected.filter(k=>!expected[i].includes(k)));
   tested++;
 }
}
console.log(tested+' responses match the independent model.');
'''],input=json.dumps(expected),text=True,check=True)
