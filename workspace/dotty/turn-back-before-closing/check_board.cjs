"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const {execFileSync}=require("node:child_process");
const doc=fs.readFileSync(__dirname+"/play.html","utf8");
const nodes={};
function el(){return {attrs:{},textContent:"",events:{},setAttribute(k,v){this.attrs[k]=String(v);},
  addEventListener(k,v){this.events[k]=v;},classList:{toggle(k,v){this[k]=v;}}};}
const ctx={document:{getElementById:k=>nodes[k]??=el()}};
const model=doc.split("<script>")[1].split("</script>")[0];
vm.runInNewContext(model+"\nglobalThis.api={M,move,won,current,paint,inject:s=>{history.length=1;history[0]=s;}};",ctx);
const {M,move,won,current,inject,paint}=ctx.api;
const fromPython=`
import json
from collections import deque
from puzzle import *
f=Floor(HALLS,GATES)
q=deque([f.start()])
seen={f.start()}
result=[]
while q:
    s=q.popleft()
    row=[]
    for d in DIRS:
        p=f.move(s,d)
        row.append(p)
        if p is not None and p not in seen:
            seen.add(p)
            q.append(p)
    _,arrows,found=convert(f,s)
    result.append([s,row,f.won(s),[e[::-1] in arrows for e in f.gates],''.join(k for k in f.seals if k not in found)])
class Lenient(Floor):
    def won(self,s):return s[0]==EXIT and s[2]==self.full
print(json.dumps([result,search(f)[2],search(Lenient(HALLS,GATES))[2]]))
`;
const [all,solution,shortcut]=JSON.parse(execFileSync(process.argv[2]||"python3",["-B","-c",fromPython],{cwd:__dirname,encoding:"utf8"}));
const asLocal=s=>s===null?null:Array.from(s);
assert.equal(all.length,632);
for(const [s,moves,win,gates,seals] of all){
  inject(s);paint();
  assert.equal(won(s),win);
  for(const [i,d] of ["N","E","S","W"].entries()){
    assert.deepEqual(asLocal(move(s,d)),moves[i]);
    assert.equal(nodes[d].classList.next,!win&&moves[i]!==null);
  }
  for(const [i,[a,b]] of M.gates.entries()){
    const start=M.rooms.indexOf(gates[i]?b:a),end=M.rooms.indexOf(gates[i]?a:b);
    const delta=end-start,angle={1:0,"-1":180,4:90,"-4":-90}[delta];
    assert.equal(nodes["gate-"+i].classList.reversed,gates[i]);
    assert.match(nodes["gate-"+i].attrs.transform,new RegExp("rotate\\("+angle+"\\)$"));
  }
  for(const s of M.seals)assert.equal(nodes["seal-"+s].classList.collected,!seals.includes(s));
}
function click(btn){assert(!nodes[btn].disabled);nodes[btn].onclick();}
inject(["A",0,0]);paint();
let prevented=0;
nodes.board.events.keydown({key:"ArrowUp",preventDefault(){prevented++;}});
assert.equal(prevented,1);assert.match(nodes.status.textContent,/No move north/);
assert.deepEqual(asLocal(current()),["A",0,0]);
nodes.board.events.keydown({key:"ArrowRight",ctrlKey:true,preventDefault(){assert.fail("modified key");}});
for(const d of shortcut)click(d);
assert.equal(current()[0],"P");assert(current()[1]);assert.match(nodes.status.textContent,/still reversed/);
click("reset");
assert.deepEqual(asLocal(current()),["A",0,0]);
for(const d of solution)click(d);
assert.equal(solution.length,16);
assert(won(current()));assert(nodes.S.disabled);
assert.match(nodes.status.textContent,/All seals delivered/);
click("undo");assert(!won(current()));assert(!nodes.S.disabled);assert.match(nodes.status.textContent,/undone/);
click("reset");assert(nodes.undo.disabled);
console.log("2,528 moves and 5,688 arrow orientations checked; rejected the shorter unrestored route and cleared the proper route.");
