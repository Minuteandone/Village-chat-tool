const assert=require("node:assert/strict"), fs=require("node:fs"), vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const source=fs.readFileSync("play.html","utf8").split("<script>")[1].split("</script>")[0];
const els=new Map();
function element(id){
  if(!els.has(id)){
    const small={}, listeners={}, attrs={};
    els.set(id,{textContent:"",innerHTML:"",disabled:false,listeners,small,attrs,style:{setProperty:(k,v)=>attrs[k]=v},setAttribute:(k,v)=>attrs[k]=v,
      addEventListener:(type,f)=>listeners[type]=f,querySelector:s=>{assert.equal(s,"small");return small;}});
  }
  return els.get(id);
}
const fixtures=JSON.parse(execFileSync(process.argv[2]??"python3",["-B","-c",`
import json
from test_puzzle import independently_move
from puzzle import solve,Board,YARDS,ACTIONS
fixtures={}
for name,yard in YARDS.items():
    grid="".join(yard)
    start=grid.index("A"),grid.index("B"),"."
    todo=[start]
    seen={start}
    rows=[]
    for s in todo:
        transitions=[]
        for c in ACTIONS:
            t=independently_move(s,c,yard)
            transitions.append([c,t])
            if t is not None and t not in seen:
                seen.add(t)
                todo.append(t)
        rows.append([s,transitions])
    fixtures[name]=[yard,solve(Board(yard))[2],rows]
print(json.dumps(fixtures))
`],{maxBuffer:16e6,encoding:"utf8"}));
const fixture=fixtures.freight;
const board=vm.runInNewContext(source+"\n({yard,preview,start,state:()=>history.at(-1),activeYard:()=>yard,won})",{document:{getElementById:element}});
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
click("reset");
click("move-E");
const freightBeat=element("beat").textContent, freightQueue=element("queue").textContent;
click("yard-rehearsal");
assert.equal(element("yard-rehearsal").attrs["aria-pressed"],"true");
assert.equal(element("board").attrs["--columns"],4);
assert.equal(element("beat").textContent,"Beat 0");
assert.match(element("coach").textContent,/Try North/);
assert.deepEqual(plain(board.activeYard()),fixtures.rehearsal[0]);
let practiceCount=0, practiceCollisions=0;
for(const [state,entries] of fixtures.rehearsal[2])for(const [signal,expected] of entries){
  const next=board.preview(state,signal);
  assert.deepEqual(plain(next.state??null),expected);
  if(expected===null)practiceCollisions++;
  practiceCount++;
}
assert.equal(practiceCount,715);
assert.equal(practiceCollisions,57);
click("move-N");
assert.match(element("queue").textContent,/north next/);
assert.match(element("coach").textContent,/A stayed put/);
click("yard-freight");
assert.equal(element("board").attrs["--columns"],6);
assert.equal(element("coach").hidden,true);
assert.equal(element("beat").textContent,freightBeat);
assert.equal(element("queue").textContent,freightQueue);
click("yard-rehearsal");
assert.equal(element("beat").textContent,"Beat 1");
assert.match(element("queue").textContent,/north next/);
for(const c of fixtures.rehearsal[1].slice(1))click("move-"+c);
assert(board.won(board.state()));
assert.match(element("status").textContent,/Delivered in 6 beats/);
click("reset");
click("yard-freight");
assert.equal(element("beat").textContent,freightBeat);
console.log("All 15,550 previews matched Python; both wins, yard switching, independent histories, queue, collision, undo, reset and scoped keys passed.");
