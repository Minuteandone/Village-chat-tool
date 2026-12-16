"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const expected=JSON.parse(execFileSync(process.argv[2]||"python",["-B","-c",`import brake,json
y=brake.Yard(brake.LEVEL)
p,w,g=y.search()
print(json.dumps(dict(rows=brake.LEVEL, states=[[s,[y.step(s,a) for a in brake.ACTIONS]] for s in p], win=p[g[0]])))`],{maxBuffer:16e6,encoding:"utf8"}));
const source=fs.readFileSync("play.html","utf8").match(/<script>([\s\S]+?)<\/script>/)[1], els={}, keys={};
const get=id=>els[id]??={innerHTML:"",textContent:"",attrs:{},events:{},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this.events[k]=f}};
const vmx=vm.createContext({document:{getElementById:get,addEventListener(k,f){keys[k]=f}}});
vm.runInContext(source,vmx);
const run=s=>JSON.parse(vm.runInContext("JSON.stringify("+s+")",vmx));
assert.deepEqual(run("rows"),expected.rows);
const predict=vm.runInContext("predict",vmx), actions=run("actions");
let catches=0,passes=0,tests=0;
function same(p,q){return p[0]===q[0]&&p[1]===q[1]}
for(const [state,results] of expected.states){
 for(const [i,action] of actions.entries()){
  const r=predict(state,action);tests++;
  assert.equal(JSON.stringify(r.next),JSON.stringify(results[i]));
  if(r.next){
   const des=r.put?r.next[1][0]:r.next[0];
   assert(same(r.path.at(-1),des));
   if(r.caught){catches++;assert(state[1]&&same(des,state[1][0])&&r.next[1]===null)}
   if(r.passed){passes++;assert(state[1]&&r.path.some(p=>same(p,state[1][0]))&&r.next[1]!==null)}
  }else assert.equal(r.path.length,0);
 }
}
assert(catches>0&&passes>0);
get("S").events.focus();assert.match(get("board").innerHTML,/tile trace stop/);
const keyboard=(key,shiftKey=false)=>keys.keydown({key,shiftKey,preventDefault(){}});
keyboard("ArrowDown");assert.match(get("facts").textContent,/Moves: 1/);
get("undo").events.click();assert.match(get("facts").textContent,/Moves: 0/);
const keymap={N:"ArrowUp",E:"ArrowRight",S:"ArrowDown",W:"ArrowLeft"};
for(const [i,a] of expected.win.entries()){
 if(i%2===0)get(a).events.click();
 else keyboard(keymap[a.at(-1)],a.startsWith("P"));
}
assert.match(get("facts").textContent,/Depot cleared.*A and B.*carried.*Moves: 19/);
get("E").events.click();assert.match(get("facts").textContent,/Moves: 19/);
get("undo").events.click();assert.match(get("facts").textContent,/Moves: 18/);
get("reset").events.click();assert.match(get("facts").textContent,/Moves: 0/);
assert.match(get("map").textContent,/Row 1 wall columns/);
console.log(tests+" simulated moves against Python; "+catches+" catches and "+passes+" pass-through traces; keyboard, pointer, win lock, undo and reset checked.");
