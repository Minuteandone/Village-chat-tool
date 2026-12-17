const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const {execFileSync}=require('node:child_process');
const path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'play.html'),'utf8');
const code=html.match(/<script id="model">([\s\S]*?)<\/script>/)[1];
const rooms=JSON.parse(html.match(/<script id="rooms" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const {parse,preview,liveStates,stateId,undoCount}=vm.runInNewContext(code+'\n({parse,preview,liveStates,stateId,undoCount})');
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
    def can_finish(start):
        todo=[start]; visited={start}
        for pos in todo:
            if pos[0]==r.goal:
                return True
            for action in DIRECTIONS:
                after=r.step(pos,action)
                if after is not None and after not in visited:
                    visited.add(after);todo.append(after)
        return False
    paths={r.start:[r.start]}
    queue=[r.start]
    for pos in queue:
        if pos[0]==r.goal:
            continue
        for action in DIRECTIONS:
            after=r.step(pos,action)
            if after is not None and after not in paths:
                paths[after]=paths[pos]+[after];queue.append(after)
    truth={pos:can_finish(pos) for pos in queue}
    recovery=[[pos,truth[pos],past,next(i for i,t in enumerate(reversed(past)) if truth[t])]
               for pos,past in paths.items()]
    result[name]=[r.start,r.goal,checks,recovery]
print(json.dumps(result))
`],{cwd:__dirname,encoding:'utf8'}));
let n=0, checked=0, stuck=0;
for(const [name,[s,g,checks,recovery]] of Object.entries(oracle)){
 const r=parse(rooms[name]), live=liveStates(r);
 for(const [state,reachable,history,undo] of recovery){
   assert.equal(live.has(stateId(state)),reachable);
   assert.equal(undoCount(history,live),undo);
   if(!reachable)stuck++;
   checked++;
 }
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

assert.equal(checked,216);assert.equal(stuck,6);
console.log(checked+' recovery states checked by independent forward searches; '+stuck+' are stuck.');
