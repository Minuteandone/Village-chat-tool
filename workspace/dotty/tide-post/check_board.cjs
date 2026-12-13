"use strict";
const assert = require("node:assert/strict");
const {execFileSync} = require("node:child_process");
const fs = require("node:fs");
const vm = require("node:vm");
const html = fs.readFileSync(__dirname+"/play.html", "utf8");
const scripts = [...html.matchAll(/<script>([\s\S]+?)<\/script>/g)].map(m=>m[1]);
assert.equal(scripts.length,2);
assert.doesNotMatch(html, /(?:src|href)\s*=|fetch\(/);
const python = process.argv[2] || "python3";
const reference = JSON.parse(execFileSync(python, ["-B","-c",`
import json, tide
def tup(s):
    return list(vars(s).values())
states = [tide.State()]
seen = set(states)
actions = ("n", "e", "s", "w", ".")
table = []
for s in states:
    transitions = []
    for action in actions:
        dst, _ = tide.step(s, action)
        transitions.append(tup(dst))
        if dst not in seen:
            seen.add(dst)
            states.append(dst)
    table.append((tup(s), tide.won(s), transitions))
print(json.dumps([tide.BOARD, table, tide.solve()[2]]))
`], {cwd:__dirname,encoding:"utf8"}));
const context = vm.createContext({});
vm.runInContext(scripts[0], context);
const model = vm.runInContext("tide",context);
const plain = value => JSON.parse(JSON.stringify(value));
assert.deepEqual(plain(model.board),reference[0]);
assert.equal(reference[1].length,65);
for (const [state,win,expected] of reference[1]) {
  assert.equal(model.won(state),win);
  for (const [i,a] of [...model.actions].entries()) {
    const result = model.probe(state,a);
    assert.deepEqual(plain(result.state),expected[i],JSON.stringify({state,a}));
    assert.equal(result.state === state, JSON.stringify(state) === JSON.stringify(expected[i]));
    assert.ok(result.short);
  }
}
class El {
  constructor() { this.children=[]; this.attrs={}; this.dataset={}; this.events={}; }
  addEventListener(k,fn) { this.events[k]=fn; }
  setAttribute(k,v) { this.attrs[k]=v; }
  appendChild(node) { this.children.push(node); }
  click() { if (!this.disabled) this.events.click(); }
}
const els = Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>[m[1],new El()]));
const doc = new El();
doc.getElementById = id => els[id];
doc.createElement = () => new El();
context.document=doc;
vm.runInContext(scripts[1],context);
const chart = els["play-area"] || els.tiles;
const hint = els["hint-summary"] || new El();
const keyboard = (key,args={},target=chart) => {
  let prevented=false;
  const event={key,target,preventDefault(){this.defaultPrevented=true;prevented=true;},...args};
  // Bubble through the target and document; chart contents also bubble through the chart.
  const chain = target===els.tiles && target!==chart ? [target,chart,doc] : [target,doc];
  for (const currentTarget of chain) currentTarget.events.keydown?.(Object.assign(event,{currentTarget}));
  return prevented;
};
assert.equal(els.tiles.children.length,30);
assert.equal(keyboard("ArrowRight",{},hint),false,"Help focus must not walk");
assert.equal(keyboard("Enter",{},hint),false);
assert.equal(keyboard(" ",{},hint),false);
assert.equal(keyboard("ArrowRight",{},els.undo),false);
assert.match(els.status.textContent,/0 actions/);
assert.match(els.tiles.attrs["aria-label"],/Row 1, column 1/);
assert.equal(els.undo.disabled,true);
assert.equal(els["hint-wait"].textContent,"Needs a bench");
els.wait.click();
assert.match(els.log.textContent,/only wait on a bench/);
assert.equal(els.now.textContent,"Now: 0");
assert.equal(keyboard("ArrowRight",{ctrlKey:true}),false);
assert.equal(keyboard("ArrowRight",{shiftKey:true}),false);
assert.equal(keyboard("ArrowRight",{isComposing:true}),false);
assert.equal(keyboard("ArrowRight",{defaultPrevented:true}),false);
assert.equal(keyboard("constructor"),false);
assert.equal(keyboard("ArrowRight",{},els.tiles),false);
assert.equal(keyboard("ArrowRight",{repeat:true}),true);
assert.match(els.status.textContent,/0 actions/);
const keys = {n:"ArrowUp",e:"ArrowRight",s:"ArrowDown",w:"ArrowLeft",".":"."};
const route = reference[2];
for (const [i,a] of [...route].entries()) {
  if (i%2===0) assert.equal(keyboard(keys[a]),true);
  else els[a==="."?"wait":a].click();
  assert.equal(els.now.textContent,"Now: "+((i+1)%3));
  assert.equal(els.next.textContent,"Next: "+((i+2)%3));
  assert.equal(els.tiles.children.filter(e=>e.className.includes(" here")).length,1);
  assert.ok(els.tiles.children.every(e=>!e.className.includes(" open")||e.textContent===String((i+2)%3)));
  if (i===2) {
    assert.equal(els["hint-s"].textContent,"Needs tide 2");
    assert.equal(keyboard(".",{},hint),false,"Help focus must not spend a wait");
    assert.equal(keyboard("U",{},hint),false,"Help focus must not undo");
    assert.equal(els.now.textContent,"Now: 0");
    assert.match(els.status.textContent,/3 actions/);
  }
  if (i===3) assert.equal(els["hint-s"].textContent,"Gate 2 open");
  if (i===10) assert.match(els.status.textContent,/Parcel held/);
}
assert.match(els.status.textContent,/22 actions · Delivered/);
assert.match(els.log.textContent,/Parcel delivered!/);
assert.equal(keyboard("R",{},hint),false,"Help focus must not reset a delivery");
assert.match(els.status.textContent,/22 actions · Delivered/);
els.n.click();
assert.match(els.log.textContent,/Already delivered/);
assert.match(els.status.textContent,/22 actions/);
keyboard("U");
assert.match(els.status.textContent,/21 actions · Parcel held/);
els.s.click();
assert.match(els.status.textContent,/22 actions · Delivered/);
assert.equal(keyboard("r"),true);
assert.match(els.status.textContent,/0 actions · Parcel on quay/);
els.e.click();
els.reset.click();
assert.match(els.status.textContent,/0 actions · Parcel on quay/);
assert.equal(els.undo.disabled,true);
console.log("Tide Post: all 325 transitions from 65 states match Python. Mixed-input delivery, phase previews, help-focus isolation, undo and restart checked.");
