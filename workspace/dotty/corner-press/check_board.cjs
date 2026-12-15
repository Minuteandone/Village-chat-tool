"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const {createHash}=require("node:crypto"),{execFileSync}=require("node:child_process");
const html=fs.readFileSync(__dirname+"/play.html","utf8"),nodes={},events={};
const el=()=>({children:[],attrs:{},append(e){this.children.push(e);},setAttribute(k,v){this.attrs[k]=v;}});
const get=id=>nodes[id]??=el();
const ctx={document:{createElement:el,getElementById:get,addEventListener(k,f){events[k]=f;}}};
vm.runInNewContext(html.split("<script>")[1].split("</script>")[0]+
    "\nglobalThis.api={initial,step,DATA,PRACTICE,practiceStart,practiceState:()=>trial,current:()=>state};",ctx);
const {initial,step,DATA,PRACTICE,practiceStart,practiceState,current}=ctx.api;
const pack=s=>JSON.stringify([s.pos,s.heading,s.ink]);
const visited=new Set([pack(initial)]),q=[initial],hash=createHash("sha256");
let edges=0;
for(const s of q){
  for(let d=0;d<4;d++){
    const nxt=step(s,d).next;
    const key=nxt?pack(nxt):"-";
    hash.update(key+"\n");edges++;
    if(nxt&&!visited.has(key)){visited.add(key);q.push(nxt);}
  }
}
const independent=`
import json,hashlib
from press import INITIAL, DIRS, TARGET, census, step
def pack(s):return json.dumps([s.pos,s.heading,s.ink],separators=(",",":"))
seen={INITIAL};q=[INITIAL];h=hashlib.sha256()
for s in q:
    for cmd in DIRS:
        n,_=step(s,cmd)
        h.update(((pack(n) if n else "-")+"\\n").encode())
        if n and n not in seen:
            seen.add(n);q.append(n)
print(h.hexdigest(),len(q),census(TARGET)[0][TARGET][2])
`;
const [digest,total,solution]=execFileSync(process.argv[2]||"python3",["-B","-c",independent],
  {cwd:__dirname,encoding:"utf8"}).trim().split(" ");
assert.equal(visited.size,+total);
assert.equal(edges,179684);
assert.equal(hash.digest("hex"),digest);
assert(!html.includes(solution));
const click=k=>get(k).onclick();
assert.equal(get("W").attrs["aria-disabled"],"true");
click("W");assert.match(get("notice").textContent,/U-turn/);
assert.equal(pack(current()),pack(initial));
let prevented=false;
events.keydown({key:"ArrowRight",preventDefault(){prevented=true;}});
assert(prevented);
assert.equal(get("hint-S").textContent,"Pad 4: blank → R.");
const old=pack(current());click("S");
assert.equal(current().ink[3],"R");
assert.match(get("notice").textContent,/Pad 4/);
click("undo");assert.equal(pack(current()),old);
click("reset");
for(const d of "EEEEE")click(d);
click("E");assert.match(get("notice").textContent,/Exit checks/);
assert.equal(current().pos[0],5);
click("reset");
let overwrites=0;
for(const d of solution){
  const before=current();click(d);
  for(let i=0;i<before.ink.length;i++)if(before.ink[i]!=="-"&&before.ink[i]!==current().ink[i])overwrites++;
}
assert.equal(overwrites,5);
assert.equal(current().ink,DATA.target);
assert.equal(get("notice").textContent,"Delivered in 30 moves.");
click("N");assert.match(get("notice").textContent,/Already delivered/);
click("undo");click("E");assert.equal(get("notice").textContent,"Delivered in 30 moves.");
console.log(visited.size+" matching states, "+edges+" choices, keyboard move, stamp previews, undo/reset, blocked exit and full win checked.");

// In this round there are five reachable states, with one successful two-move route.
const prac=[practiceStart],pracSeen=new Set([pack(practiceStart)]),wins=[];
for(const v of prac)for(let d=0;d<4;d++){
  const n=step(v,d,PRACTICE).next;
  if(!n)continue;
  if(n.pos.join(",")==="1,0")wins.push([pack(v),d,n.ink]);
  if(!pracSeen.has(pack(n))){pracSeen.add(pack(n));prac.push(n);}
}
assert.equal(prac.length,5);assert.equal(wins.length,1);
assert.deepEqual(wins[0],['[[1,1],1,"R"]',0,"L"]);
click("reset");click("E");
const snapshot=pack(current());
click("practice-E");
assert.match(get("practice-hint-N").textContent,/R → L/);
assert.match(get("practice-hint-S").textContent,/R → R/);
events.keydown({key:"ArrowUp",target:{closest:s=>s==="#practice"},preventDefault(){}});
assert.equal(practiceState().ink,"L");
assert.match(get("practice-note").textContent,/Practice delivered/);
assert.equal(pack(current()),snapshot);
click("reset");assert.equal(practiceState().ink,"L");
click("practice-reset");assert.equal(pack(practiceState()),pack(practiceStart));
assert.equal(pack(current()),pack(initial));
console.log("Five practice states and 20 choices verified; practice and main controls stay separate.");
