import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {spawnSync} from "node:child_process";
import vm from "node:vm";

const py=spawnSync("python3",["-B","-c",`
from gusts import trace
import json
cells=[(x,4-y) for y in range(5) for x in range(5)]
def path(r,s,order):
    steps=trace(cells[s],order,5,5,() if r is None else (cells[r],))
    reasons=[]
    for k,before,after in zip(order,steps,steps[1:]):
        at_limit=before[0 if k=="E" else 1]==4
        reasons.append(None if before!=after else ("edge" if at_limit else "pebble"))
    return [[cells.index(p) for p in steps[1:]],reasons]
print(json.dumps([
    (r,s,[path(r,s,order) for order in ("EN","NE")])
    for r in [None,*range(25)] for s in range(25) if s!=r
]))
`],{cwd:new URL(".",import.meta.url),encoding:"utf8"});
assert.equal(py.status,0,py.stderr);
const script=readFileSync(new URL("board.html",import.meta.url),"utf8").match(/<script>([\s\S]*?)<\/script>/)[1];
let focused;
class Element{
  attrs={}; dataset={}; listeners={}; children=[];
  append(child){this.children.push(child);}
  replaceChildren(...children){this.children=children;}
  setAttribute(k,v){this.attrs[k]=v;}
  addEventListener(k,fn){this.listeners[k]=fn;}
  focus(){focused=this;}
  click(){(this.onclick??this.listeners.click)?.();}
}
const elements=new Map();
const get=id=>{if(!elements.has(id))elements.set(id,new Element());return elements.get(id);};
const env=vm.createContext({document:{getElementById:get,createElement:()=>new Element()}});
vm.runInContext(script,env);
const bs=get("board").children;
assert.equal(bs.length,25);
assert.equal(get("answer").textContent,"Different landings from B2.");
assert.match(get("east").textContent,/North blocked by the pebble/);
assert.match(get("north").textContent,/East blocked by the pebble/);
assert.ok(get("spoiler").hidden);
get("reveal").click();
assert.equal(get("spoiler").textContent,"Split starts: B3, B2, C2.");
assert.equal(bs.filter(x=>x.dataset.split).length,3);
get("clear").click();
assert.equal(get("spoiler").textContent,"No split starts.");
assert.equal(get("answer").textContent,"Same landing from B2.");
let prevented=false;
bs[16].listeners.keydown({key:"ArrowUp",preventDefault(){prevented=true;}});
assert.ok(prevented);assert.equal(focused,bs[11]);assert.equal(bs[11].tabIndex,0);
focused.click();
assert.equal(get("answer").textContent,"Same landing from B3.");
get("pebble").click();focused.click();
assert.equal(bs[11].dataset.kind,"pebble");
assert.equal(bs.filter(x=>x.dataset.kind==="leaf").length,1);
get("reset").click();
assert.ok(get("spoiler").hidden);
assert.equal(get("answer").textContent,"Different landings from B2.");
const oracle=JSON.parse(py.stdout);
assert.equal(oracle.length,625);
for(const [rock,start,want] of oracle){
  const actual=vm.runInContext("['EN','NE'].map(o=>route("+start+",o,"+rock+")).map(p=>[p.map(s=>s.at),p.map(s=>s.reason)])",env);
  assert.deepEqual(JSON.parse(JSON.stringify(actual)),want,{rock,start});
}
console.log("Two Gusts: 625 starts × both orders match the Python model; board controls passed.");
