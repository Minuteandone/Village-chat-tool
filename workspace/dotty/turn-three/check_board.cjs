"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const model=JSON.parse(execFileSync(process.argv[2]||"python",["-B","-c",`import json, tray
print(json.dumps(dict(main=tray.START, practice=tray.PRACTICE, goal=tray.TARGET,
 moves=[[s,[tray.step(s,m) for m in tray.MOVES]] for s in tray.search(tray.TARGET)[0]],
 routes={name:tray.search(s)[2][tray.TARGET] for name,s in [('main',tray.START),('practice',tray.PRACTICE)]})))`],{encoding:"utf8"}));
const html=fs.readFileSync("play.html","utf8");
const script=html.match(/<script>([\s\S]+?)<\/script>/)[1],els={},keys={};
const get=id=>els[id]??={innerHTML:"",textContent:"",attrs:{},events:{},
 setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this.events[k]=f}};
const ctx=vm.createContext({document:{getElementById:get,addEventListener(k,f){keys[k]=f}}});
vm.runInContext(script,ctx);
const read=s=>JSON.parse(vm.runInContext("JSON.stringify("+s+")",ctx));
const step=vm.runInContext("next",ctx);
const cases=["L","R","F"];
assert.deepEqual(read("start"),{main:model.main,practice:model.practice});
assert.equal(read("goal"),model.goal);
const tokens=s=>[...s].map(c=>c.toUpperCase()+(c===c.toUpperCase()?"+":"−")).join(" ");
const spoken=s=>[...s].map(c=>c.toUpperCase()+" "+(c===c.toUpperCase()?"front":"back")).join(", ");
for(const [s,results] of model.moves){
 vm.runInContext("trays.main.state="+JSON.stringify(s)+";render()",ctx);
 assert.match(get("status").textContent,new RegExp(spoken(s.slice(0,3))));
 assert.match(get("status").textContent,new RegExp(spoken(s.slice(3))));
 cases.forEach((m,i)=>{
  assert.equal(step(s,m),results[i]);
  const btn=get(m);
  if(s===model.goal)assert.equal(btn.attrs["aria-disabled"],"true");
  else {
   assert(btn.innerHTML.includes(tokens(results[i])));
   assert(btn.attrs["aria-label"].includes(spoken(results[i])));
   assert.equal(btn.attrs["aria-disabled"],"false");
  }
 });
}
const click=m=>get(m).events.click();
const key=(key,rest={})=>keys.keydown({key,preventDefault(){},...rest});
const current=()=>read("trays[active]");
const controls={L:"ArrowLeft",R:"ArrowRight",F:"f"};
click("reset");key("ArrowLeft");const saved=current();
assert.equal(saved.history.length,1);
click("practice");assert.equal(current().state,model.practice);
key("ArrowLeft",{repeat:true});key("ArrowLeft",{ctrlKey:true});
key("ArrowLeft",{target:{matches:()=>true}});
assert.equal(current().history.length,0);
for(const [i,m] of [...model.routes.practice].entries())i%2?click(m):key(controls[m]);
assert.match(get("status").textContent,/Practice tray. Tray sorted.*Moves: 2/);
click("R");assert.equal(current().history.length,2);
key("u");assert.equal(current().history.length,1);
click("main");assert.deepEqual(current(),saved);
key("x");assert.equal(current().state,model.main);
for(const [i,m] of [...model.routes.main].entries())i%2?key(controls[m]):click(m);
assert.match(get("status").textContent,/Main tray. Tray sorted.*Moves: 16/);
key("ArrowLeft");assert.equal(current().history.length,16);
click("practice");assert.equal(current().history.length,1);
click("reset");assert.equal(current().state,model.practice);
click("main");assert.equal(current().state,model.goal);
console.log("5,760 transitions and previews match Python; both wins, independent trays, keyboard guards, undo, reset and win locks checked.");
