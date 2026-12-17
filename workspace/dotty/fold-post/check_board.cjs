const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const html=fs.readFileSync(path.join(__dirname,'play.html'),'utf8');
const data=JSON.parse(html.match(/<script id="room-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const code=html.match(/<script id="model">([\s\S]*?)<\/script>/)[1];
const model=vm.runInNewContext(code+'\n({step,initial,solved})');
const canon=o=>JSON.stringify(o);
const expected=JSON.parse(execFileSync('python',['-B','-c',`
import json
from puzzle import rooms,ACTIONS
out={}
for name,r in rooms().items():
    queue=[r.start];seen={r.start};edges=[]
    for s in queue:
        for a in ACTIONS:
            t=r.step(s,a)
            edges.append((s,a,t,s==r.goal))
            if t is not None and t not in seen:
                queue.append(t);seen.add(t)
    out[name]=[r.start,edges]
print(json.dumps(out))
`],{encoding:'utf8',cwd:__dirname}));
let n=0;
for(const [name,[start,edges]] of Object.entries(expected)){
 const r=data[name]; assert.equal(canon(model.initial(r)),canon(start));
 for(const [s,a,t,v] of edges){
   assert.equal(canon(model.step(r,s,a)),canon(t));
   assert.equal(model.solved(r,s),v);n++;
 }
}
console.log(n+' reachable action results match the terminal game.');
