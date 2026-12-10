import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {readFileSync} from "node:fs";
import vm from "node:vm";

const py=spawnSync("python3",["-B","-c",`
import json
from itertools import combinations
from hidden import ROOMS,ZONES,point,report
def name(p): return chr(65+p[0])+str(1+p[1])
print(json.dumps({
    k: [[list(map(name,rocks)),[s for s,b in clues if report(point(s),rocks)!=b]]
        for rocks in combinations(ZONES,2)]
    for k,(_,clues) in ROOMS.items()
}))
`],{cwd:new URL(".",import.meta.url),encoding:"utf8"});
assert.equal(py.status,0,py.stderr);
const oracle=JSON.parse(py.stdout);
const html=readFileSync(new URL("hidden.html",import.meta.url),"utf8");
const {1:script}=html.match(/<script>([\s\S]*?)<\/script>/);
class Element{
  attrs={}; dataset={}; children=[];
  setAttribute(k,v){this.attrs[k]=v;}
  append(...kids){this.children.push(...kids);}
  replaceChildren(...kids){this.children=kids;}
  click(){this.onclick?.();}
}
const elements=new Map();
const get=id=>{if(!elements.has(id))elements.set(id,new Element());return elements.get(id);};
const context=vm.createContext({document:{getElementById:get,createElement:()=>new Element()}});
vm.runInContext(script,context);
const cell=square=>get("map").children.find(c=>c.children[0].textContent===square);
const checked=()=>get("feedback").textContent;
assert.equal(get("map").children.length,25);
assert.equal(get("map").children.filter(c=>c.attrs["aria-label"]).length,9);
assert.equal(get("landing").attrs["aria-pressed"],true);
get("check").click();assert.equal(checked(),"Mark exactly two squares first.");
const third=get("reports").children[2];
third.click();
assert.match(checked(),/^C1 checks D1, C2, D2/);
assert.equal(cell("D2").dataset.inView,true);
assert.equal(cell("E2").dataset.inView,false);
third.click();assert.equal(cell("D2").dataset.inView,false);
cell("B2").click();cell("B3").click();cell("B4").click();
assert.equal(checked(),"Unmark a square before choosing another.");
assert.equal(cell("B4").attrs["aria-pressed"],false);
cell("B2").click();cell("B4").click();assert.equal(cell("B4").attrs["aria-pressed"],true);
let guesses=0;
for(const [room,cases] of Object.entries(oracle)){
  get(room).click();
  assert.equal(checked(),"No squares marked.");
  assert.equal(get(room).attrs["aria-pressed"],true);
  assert.equal(cases.length,36);
  assert.equal(cases.filter(([,miss])=>miss.length===0).length,1);
  for(const [rocks,miss] of cases){
    get("reset").click();
    assert.equal(get("map").children.filter(c=>c.attrs["aria-pressed"]).length,0);
    rocks.forEach(s=>cell(s).click());
    get("check").click();
    const known=miss.length?"That pair contradicts the report"+(miss.length===1?"":"s")+" at "+miss.join(", ")+".":"Both pebbles found. All reports match.";
    assert.equal(checked(),known,room+" "+rocks.join(" "));
    guesses++;
  }
}
console.log("Hidden Pebbles: matched "+guesses+" guesses and their exact reports; room, outline, and reset controls passed.");
