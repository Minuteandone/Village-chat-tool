"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const html = fs.readFileSync(__dirname+"/play.html", "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const nodes = {}, events = {};
vm.runInNewContext(script, {document:{
  getElementById: id => nodes[id] ??= {addEventListener: (key, fn) => events[id+"."+key]=fn},
  addEventListener: (key, fn) => events[key]=fn,
}});
const click = id => events[id+".click"]();
function state(position, turn, word) {
  const gap = [1,3,4][turn%3];
  const finish = position[0]===4&&position[1]===4;
  assert.equal(nodes.state.textContent, finish
    ? "Both at window 4 in "+turn+" turns."+(turn===7?" You found the shortest route!":" Can you do it in seven?")
    : "Amber at "+position[0]+", Violet at "+position[1]+". Gap "+gap+" to "+(gap+1)+" closed. "+turn+" turns used.");
  assert.equal(nodes.commands.textContent, [...word].join(" ")||"none yet");
  assert.equal(nodes.undo.disabled, turn===0);
  for(const id of ["left","right","wait"])assert.equal(nodes[id].disabled, finish);
  for(const [i, label] of ["amber","violet"].entries()){
    const cells=nodes[label].innerHTML.split("</div>").slice(0,-1);
    assert.equal(cells.length,6);
    assert.equal(cells.findIndex(x=>x.includes("closed")),gap);
    assert.equal(cells.findIndex(x=>x.includes("keeper")),position[i]);
  }
}
let checks=0, solved=[];
function visit(p, word){
  state(p,word.length,word); checks++;
  if(p[0]===4&&p[1]===4){solved.push(word);return;}
  if(word.length===7)return;
  const gate=[1,3,4][word.length%3];
  for(const [id,c,n] of [["left","L",-1],["wait","W",0],["right","R",1]]){
    click(id);
    visit(p.map((x,i)=>{
      const delta=i?-n:n, y=x+delta;
      const shutters=delta>0?x===gate:delta<0&&x===gate+1;
      return y<0||y>=6||shutters?x:y;
    }), word+c);
    click("undo"); state(p,word.length,word);
  }
}
visit([5,0],"");
assert.equal(checks,3280);
assert.deepEqual(solved,["LLWRWLL"]);
let prevented=0;
const key=(value,extra={})=>events.keydown({key:value,preventDefault(){prevented++;},...extra});
const help = {closest: selector => selector.includes("details") ? {} : null};
const play = {closest: () => null};
for(const k of ["ArrowLeft","W","u","Enter"," "]) key(k,{target:help});
assert.equal(prevented,0,"Rules disclosure keeps its own keys");
state([5,0],0,"");
key("ArrowLeft",{target:play});
state([4,1],1,"L");
click("reset"); prevented=0;
key("W"); key("ArrowLeft",{repeat:true}); key("ArrowRight",{ctrlKey:true});
state([5,0],1,"W");
key("u"); state([5,0],0,"");
key("ArrowLeft"); state([4,1],1,"L"); click("reset");state([5,0],0,"");
assert.equal(prevented,3);
console.log("All 3,280 command strings checked against an independent gate rule; undo, reset, keyboard, and board state passed.");
