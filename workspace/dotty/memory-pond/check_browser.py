"""Check the generated JS against both directions of the terminal model."""
import json
import subprocess
from build_browser import build, ROOT
from census import SIZE, pack, unpack

page=(ROOT/'pond.html').read_text()
assert page==build()
predictions=[(pack(p.step(-1)),pack(p.step(1))) for n in range(SIZE) for p in [unpack(n)]]
js=page.split('<script>\n',1)[1].split('// BROWSER',1)[0]
subprocess.run(['node','-e',js+'''
const assert=require('node:assert/strict');
const cases=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
const unpack=n=>({w:2,h:2,c:Array.from({length:4},(_,i)=>(n>>(4*i))&15)});
const pack=p=>p.c.reduce((n,v,i)=>n+(v<<(4*i)),0);
cases.forEach(([prev,next],n)=>{
 assert.equal(pack(step(unpack(n),-1)),prev);
 assert.equal(pack(step(unpack(n),1)),next);
});
for(const sample of Object.values(examples)){
 const origin=parse(JSON.stringify(sample));
 assert.deepEqual(rows(origin),sample);
 let s=origin;
 for(let i=0;i<40;i++)s=step(s,1);
 for(let i=0;i<40;i++)s=step(s,-1);
 assert.deepEqual(s,origin);
}
for(const bad of ['null','["0","12"]','["z"]','[1]','[]','[""]','"02"']){
 assert.throws(()=>parse(bad));
}
console.log(cases.length*2+' browser steps matched Python.');
'''],input=json.dumps(predictions),text=True,check=True)
