const assert=require("node:assert/strict"), fs=require("node:fs"), vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const source=fs.readFileSync("play.html","utf8").split("<script>")[1].split("</script>")[0];
const els=new Map();
function element(id){
  if(!els.has(id)){
    const small={}, listeners={};
    els.set(id,{textContent:"",innerHTML:"",disabled:false,listeners,small,
      addEventListener:(type,f)=>listeners[type]=f,querySelector:s=>{assert.equal(s,"small");return small;}});
  }
  return els.get(id);
}
const fixture=JSON.parse(execFileSync(process.argv[2]??"python3",["-B","-c",`
import json
from test_puzzle import START,independently_move,ACTIONS,CASE
from puzzle import solve,YARD
todo=[START]
seen={START}
rows=[]
for s in todo:
    transitions=[]
    for c in ACTIONS:
        t=independently_move(s,c)
        transitions.append([c,t])
        if t is not None and t not in seen:
            seen.add(t)
            todo.append(t)
    rows.append([s,transitions])
print(json.dumps([YARD,solve(CASE)[2],rows]))
`],{maxBuffer:16e6,encoding:"utf8"}));
const board=vm.runInNewContext(source+"\n({yard,preview,start,state:()=>history.at(-1),won})",{document:{getElementById:element}});
const plain=x=>JSON.parse(JSON.stringify(x));
assert.deepEqual(plain(board.yard),fixture[0]);
let count=0, collides=0;
for(const [state,entries] of fixture[2])for(const [signal,expected] of entries){
  const next=board.preview(state,signal);
  assert.deepEqual(plain(next.state??null),expected);
  if(expected===null){collides++;assert(next.reason);}
  count++;
}
assert.equal(count,14835);
assert.equal(collides,473);
const click=id=>element(id).listeners.click();
const key=(k,options={})=>{
  let caught=false;
  element("desk").listeners.keydown({key:k,...options,preventDefault(){caught=true;}});
  return caught;
};
assert.equal(element("beat").textContent,"Beat 0");
assert.equal(element("undo").disabled,true);
assert.match(element("queue").textContent,/wait/);
assert.equal(key("ArrowDown",{repeat:true}),false);
assert.equal(key("ArrowDown",{ctrlKey:true}),false);
assert.equal(key(" "),false);
assert.equal(key("ArrowRight"),true);
assert.equal(element("beat").textContent,"Beat 1");
assert.match(element("queue").textContent,/east next → row 5, column 5/);
assert.match(element("board").innerHTML,/forecast/);
assert.equal(key("u"),true);
assert.deepEqual(plain(board.state()),plain(board.start));
for(const c of fixture[1].slice(0,-1))click("move-"+c);
assert.equal(element("beat").textContent,"Beat 15");
assert.match(element("queue").textContent,/west next/);
click("move-.");
assert(board.won(board.state()));
assert.equal(element("beat").textContent,"Beat 16");
assert.equal(element("status").textContent,"Delivered in 16 beats.");
assert.equal(element("move-N").disabled,true);
assert.equal(key("ArrowUp"),true);
assert.equal(element("beat").textContent,"Beat 16");
click("undo");
assert.equal(element("move-N").disabled,false);
click("reset");
assert.deepEqual(plain(board.state()),plain(board.start));
const path=[...fixture[1]];
const firstCollision=fixture[2].find(([s,m])=>m.some(([,t])=>!t)&&!board.won(s));
assert(firstCollision);
const [target]=firstCollision;
const todo=[[plain(board.start),""]], visited=new Set();
for(const [state,soFar] of todo){
  if(visited.has(JSON.stringify(state)))continue;
  visited.add(JSON.stringify(state));
  if(JSON.stringify(state)===JSON.stringify(target)){
    path.splice(0,path.length,...soFar);
    break;
  }
  if(!board.won(state))for(const c of "NESW."){
    const next=board.preview(state,c);
    if(next.state)todo.push([plain(next.state),soFar+c]);
  }
}
for(const c of path)click("move-"+c);
assert.deepEqual(plain(board.state()),target);
const bad=firstCollision[1].find(([,t])=>!t)[0];
const beat=element("beat").textContent, queue=element("queue").textContent;
click("move-"+bad);
assert.equal(element("beat").textContent,beat);
assert.equal(element("queue").textContent,queue);
assert.match(element("status").textContent,/unchanged/);
console.log("All 14,835 previews matched Python; queue, collision, win, undo, reset and scoped keys passed.");
