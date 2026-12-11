"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const page = fs.readFileSync(path.join(__dirname,"play.html"),"utf8");
const scripts = [...page.matchAll(/<script(?: [^>]*)?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
assert.equal(scripts.length,2);
let focused;
class Element {
  constructor() {this.children=[];this.textContent="";this.disabled=false}
  replaceChildren(...children){this.children=children}
  append(child){this.children.push(child)}
  addEventListener(type, callback){assert.equal(type,"click");this.onclick=callback}
  click(){assert(!this.disabled);assert(this.onclick);this.onclick()}
  focus(){focused=this}
}
const nodes = Object.fromEntries([...page.matchAll(/\bid="([^"]+)"/g)].map(m=>[m[1],new Element()]));
const env=vm.createContext({document:{getElementById:id=>nodes[id],createElement:()=>new Element()}});
vm.runInContext(scripts.join("\n"),env);

// Independently transcribed board; digits are arrival dock and stamp (C/T/S).
const board=["1C 2T 3S","0S 3T 4C","1T 4S 5C","0T 2S 5C","0C 3S 5T","1S 2C 4T"].map(s=>s.split(" "));
let wins=[], removed=[0,0,0], terminals=0, prefixes=0;
function visit(at, route, marks){
  prefixes++;
  assert.equal(nodes.route.children.length,route.length);
  assert.equal(nodes.undo.disabled,route.length===1);
  assert.equal(nodes.reset.disabled,route.length===1);
  assert.equal(nodes.check.disabled,route.length!==6);
  if(route.length===6){
    terminals++;
    const wrong = [];
    if(marks.split("C").length!==4) wrong.push("circle count");
    if(new Set(route.slice(1)).size!==5) wrong.push("distinct arrivals");
    if(route.slice(1).includes(4)) wrong.push("Bell Quay");
    if(!wrong.length) wins.push(route);
    const groups=["circle count","distinct arrivals","Bell Quay"];
    groups.forEach((name,i)=>{if(wrong.every(s=>s===name)) removed[i]++});
    nodes.check.click();
    if(!wrong.length) assert.equal(nodes.feedback.textContent,"Card found at Reed Steps! Still unaddressed.");
    else assert.equal(nodes.feedback.textContent,"Check these clues again: "+wrong.join(", ")+".");
    return;
  }
  assert.equal(nodes.choices.children.length,3);
  board[at].forEach(([to,mark],i)=>{
    nodes.choices.children[i].click();
    assert.equal(focused,nodes.next);
    visit(Number(to),[...route,Number(to)],marks+mark);
    nodes.undo.click();
    assert.equal(nodes.feedback.textContent,"");
  });
}
assert.equal(nodes.board.children.length,6);
visit(0,[0],"");
assert.equal(prefixes,364);
assert.equal(terminals,243);
assert.deepEqual(wins,[[0,1,0,3,5,2]]);
assert.deepEqual(removed,[10,9,11]);
nodes.choices.children[2].click();
nodes.reset.click();
assert.equal(nodes.route.children.length,1);
assert.equal(nodes.next.textContent,"Crossing 1 from Brindle");
assert.equal(nodes.check.disabled,true);
console.log("364 route prefixes, 243 endings, one solution; each clue is necessary.");
