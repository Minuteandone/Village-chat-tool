const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const {execFileSync}=require('node:child_process');
const path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'play.html'),'utf8');
const code=html.match(/<script id="model">([\s\S]*?)<\/script>/)[1];
const rooms=JSON.parse(html.match(/<script id="rooms" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const {parse,preview}=vm.runInNewContext(code+'\n({parse,preview})');
const oracle=JSON.parse(execFileSync('python',['-B','-c',`
from puzzle import DATA, Room, DIRECTIONS
import json
result={}
for name, rows in json.loads(DATA.read_text()).items():
    r=Room(tuple(rows))
    seen={r.start}; q=[r.start]; checks=[]
    for s in q:
        for action in DIRECTIONS:
            t=r.step(s,action)
            turn=None
            if t is not None:
                if s[0] in r.plates:
                    turn='vertical' if t[1] & (1 << r.plates[s[0]]) else 'horizontal'
                if t not in seen:
                    seen.add(t); q.append(t)
            checks.append([s,action,t,turn])
    result[name]=[r.start,r.goal,checks]
print(json.dumps(result))
`],{cwd:__dirname,encoding:'utf8'}));
let n=0;
for(const [name,[s,g,checks]] of Object.entries(oracle)){
 const r=parse(rooms[name]);
 assert.equal(JSON.stringify(r.start),JSON.stringify(s));
 assert.equal(JSON.stringify(r.goal),JSON.stringify(g));
 for(const [state,a,expected,turn] of checks){
   const v=preview(r,state,a);
   assert.equal(JSON.stringify(v.next??null),JSON.stringify(expected));
   assert.equal(v.turn??null,turn);
   if(!expected)assert.ok(v.block);
   n++;
 }
}
assert.equal(n,880);
console.log(n+' reachable direction previews matched Python.');
