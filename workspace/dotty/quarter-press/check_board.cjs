"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const {execFileSync} = require("node:child_process");
class Element {
  constructor(){this.attrs={};this.events={};}
  setAttribute(k,v){this.attrs[k]=v;}
  getAttribute(k){return this.attrs[k];}
  addEventListener(k,f){this.events[k]=f;}
  replaceChildren(...children){this.children=children;}
}
const html=fs.readFileSync("play.html","utf8");
const elements=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(([,id])=>[id,new Element()]));
const dom={getElementById:id=>elements[id],createElement:()=>new Element()};
const context=vm.createContext({document:dom});
vm.runInContext(html.split("<script>")[1].split("</script>")[0],context);
const click=id=>elements[id].events.click();
const key=(key,other={})=>{
  let blocked=false;
  elements.paper.events.keydown({key,preventDefault:()=>{blocked=true;},...other});
  return blocked;
};
const oracle=JSON.parse(execFileSync(process.argv[2]||"python3",["-B","-c",`
import json
from dataclasses import asdict
from press import State, TARGET
cases = []
for ink in (0, 0xAAAA, 0xFFFF, TARGET):
    for row in range(3):
        for col in range(3):
            for gap in range(4):
                s = State(ink, row, col, gap)
                steps = [s.step(a) for a in "NWESP"]
                cases.append((asdict(s), [r*4+c for r,c in s.teeth()],
                              [asdict(t) if t is not None else None for t in steps]))
print(json.dumps(cases))
`],{encoding:"utf8"}));
const replay=vm.runInContext('(s)=>JSON.stringify([footprint(s).filter((_,i)=>i!==s.gap),[..."NWESP"].map(a=>next(s,a))])',context);
for(const [s,teeth,steps] of oracle)assert.deepEqual(JSON.parse(replay(s)),[teeth,steps]);
assert.equal(elements.preview.textContent,"Next press adds C2, C3, B3; erases nothing.");
assert.equal(elements.paper.children.filter(e=>e.className.includes(" tooth")).length,3);
assert.equal(elements.guide.children.filter(e=>e.className.includes(" ink")).length,10);
assert.equal(key("ArrowUp",{ctrlKey:true}),false);
assert.equal(key(" ",{repeat:true}),false);
assert.equal(key("ArrowUp"),true);
assert.equal(elements.north.attrs["aria-disabled"],"true");
click("north");
assert.match(elements.state.textContent,/1 actions$/);
click("undo");
assert.match(elements.state.textContent,/0 actions$/);
click("press");
assert.match(elements.state.textContent,/gap top right/);
assert.match(elements.preview.textContent,/erases C3, B3/);
click("reset");
const keys={N:"ArrowUp",W:"ArrowLeft",E:"ArrowRight",S:"ArrowDown",P:" "};
for(const a of "NPPEPWWPSSPEEP")assert(key(keys[a]));
assert.equal(elements.notice.textContent,"Lighthouse matched in 14 actions!");
click("press");
assert.equal(elements.notice.textContent,"Lighthouse matched in 14 actions!");
assert.equal(key("U"),true);
assert.match(elements.state.textContent,/13 actions$/);
click("press");
assert.equal(elements.notice.textContent,"Lighthouse matched in 14 actions!");
click("reset");
assert.equal(elements.paper.attrs["aria-label"],"Your paper. Ink: none.");
assert.equal(dom.onkeydown,undefined);
console.log(`Quarter Press: ${oracle.length} die/ink cases, ${oracle.length*5} transitions, mixed controls, edges, undo, reset and win lock passed.`);
