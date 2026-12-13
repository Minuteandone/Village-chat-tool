"use strict";
const assert=require("node:assert/strict");
const {execFileSync}=require("node:child_process");
const fs=require("node:fs");
const vm=require("node:vm");
const html=fs.readFileSync(__dirname+"/play.html","utf8");
assert.doesNotMatch(html,/(?:href|src)="https?:/);
const [logic,page]=[...html.matchAll(/<script>([\s\S]+?)<\/script>/g)].map(m=>m[1]);
const oracle=JSON.parse(execFileSync(process.argv[2]||"python3",["-B","-c",`
import json
import watershed as w
cases=[]
for mask in range(512):
    shims=[cell for i,cell in enumerate(w.SLOTS) if (mask>>i)&1]
    paths=w.traces(shims)
    cases.append([shims,w.heights(shims),paths,w.delivered(paths)])
print(json.dumps(cases))
`],{cwd:__dirname,encoding:"utf8"}));
const context=vm.createContext({});
vm.runInContext(logic,context);
const model=vm.runInContext("watershed",context);
const plain=x=>JSON.parse(JSON.stringify(x));
const index=new Map();
for (const [s,heights,drops,won] of oracle) {
  const expected={heights,drops,won};
  assert.deepEqual(plain(model.traces(new Set(s))),expected);
  index.set(s.join(),expected);
}
class Element {
  constructor(tag="div"){this.tag=tag;this.children=[];this.events={};this.attrs={};this.dataset={};}
  append(...items){this.children.push(...items);}
  setAttribute(k,v){this.attrs[k]=v;}
  addEventListener(k,fn){this.events[k]=fn;}
  click(){if(!this.disabled) this.events.click();}
}
const nodes=Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>[m[1],new Element()]));
context.document={createElement:tag=>new Element(tag),getElementById:id=>nodes[id]};
vm.runInContext(page,context);
const cells=nodes.cells.children, sockets=[...model.sockets];
assert.equal(cells.length,25);
assert.equal(cells.filter(c=>c.tag==="button").length,9);
let checked=0;
function check(s) {
  const {heights,drops,won}=index.get(s.join());
  assert.equal(nodes.budget.textContent,s.length+" of 3 shims in use");
  for (const [i,c] of cells.entries()) {
    assert.equal(c.children[1].textContent,heights[i]);
    if(sockets.includes(i)) {
      assert.equal(c.attrs["aria-pressed"],String(s.includes(i)));
      assert.equal(c.attrs["aria-describedby"],c.children[1].id);
    }
  }
  for(const [i,p] of drops.entries()) {
    const points=nodes["track"+(i+1)].attrs.points.split(" ");
    assert.deepEqual(points.map(x=>x.split(",").map(n=>Math.floor(Number(n)/100))).map(([x,y])=>y*5+x),p);
    assert.ok(nodes["path"+(i+1)].textContent.startsWith(p.map(model.label).join(" → ")+" · "));
  }
  assert.equal(nodes.message.textContent.startsWith("Both drops reached"),won);
}
function visit(s,from) {
  checked++;check(s);
  if (s.length===3) return;
  for (let j=from;j<sockets.length;j++) {
    const cell=sockets[j];
    cells[cell].click();
    visit([...s,cell],j+1);
    nodes.undo.click();
    check(s);
  }
}
visit([],0);
assert.equal(checked,130);
assert.equal(nodes.undo.disabled,true);
for(const cell of [6,7,11,0]) cells[cell].click();
check([6,7,11]);
assert.match(nodes.message.textContent,/Remove one first/);
nodes.undo.click();check([6,7]);
cells[11].click();check([6,7,11]);
cells[7].click();check([6,11]);
nodes.reset.click();check([]);
assert.equal(nodes.undo.disabled,true);
console.log("Two Drops: 512 models and 130 rendered layouts match Python; budget, removing a shim, undo and reset verified.");
