"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const vm=require("node:vm");
const {execFileSync}=require("node:child_process");
class El {
  constructor() { this.children=[];this.attributes={};this.events={}; }
  setAttribute(name,value){ this.attributes[name]=value; }
  append(node){ this.children.push(node); }
  replaceChildren(...all){ this.children=all; }
  addEventListener(name,fn){ this.events[name]=fn; }
}
const html=fs.readFileSync("diagram.html","utf8");
const ids=Object.fromEntries([...html.matchAll(/\sid="([^"]+)"/g)].map(m=>[m[1],new El()]));
const ctx=vm.createContext({document:{getElementById:id=>ids[id],
  createElement:()=>new El(),createElementNS:()=>new El()}});
vm.runInContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],ctx);
const data=JSON.parse(vm.runInContext("JSON.stringify(data)",ctx));
const result=JSON.parse(execFileSync(process.env.PYTHON||"python3",["-B","audit.py"],{encoding:"utf8"}));
assert.deepEqual(data.permutations,result.permutations);
assert.deepEqual(data.edges,result.edges);
assert.equal(ids.pick.children.length,8);
assert.equal(ids.count.textContent,"8 preserve edges; 2 also preserve distances.");
const coords=(e,keys)=>keys.map(k=>e.attributes[k]);
const shape=v=>v.children.filter(e=>e.attributes.class==="edge").map(e=>[coords(e,["x1","y1"]).join(","),
  coords(e,["x2","y2"]).join(",")].sort().join(";")).sort();
const dist=(a,b)=>Math.hypot(data.points[a][0]-data.points[b][0],data.points[a][1]-data.points[b][1]);
let good=0,distances=0;
for (const [index,p] of data.permutations.entries()) {
  ids.pick.value=String(index); ids.pick.events.change();
  assert.deepEqual(shape(ids.original),shape(ids.relabel));
  const anchor=[...ids.relabel.children].filter(e=>"x" in e.attributes);
  assert.deepEqual(anchor.map(e=>coords(e,["x","y"])),p.map(x=>data.points[x]));
  let match=true;
  for(let a=0;a<p.length;a++) for(let b=a+1;b<p.length;b++) {
    if(dist(a,b)!==dist(p[a],p[b])) match=false;
    distances++;
  }
  const ourWitness=JSON.parse(vm.runInContext("JSON.stringify(witness(data.permutations["+index+"]))",ctx));
  if(match) {
    good++;
    assert.equal(ourWitness,null);
    assert.match(ids.status.textContent,/All 21 distances/);
    assert.equal(ids.original.children.filter(e=>e.attributes.class==="witness").length,0);
    assert.equal(ids.relabel.children.filter(e=>e.attributes.class==="witness").length,0);
  } else {
    const [a,b]=ourWitness;
    assert.notEqual(dist(a,b),dist(p[a],p[b]));
    assert(ids.status.textContent.includes(dist(a,b).toFixed(1)));
    assert(ids.status.textContent.includes(dist(p[a],p[b]).toFixed(1)));
    for (const [view,perm] of [[ids.original,[0,1,2,3,4,5,6]],[ids.relabel,p]]) {
      const line=view.children.filter(e=>e.attributes.class==="witness");
      assert.equal(line.length,1);
      assert.deepEqual(coords(line[0],["x1","y1","x2","y2"]),[...data.points[perm[a]],...data.points[perm[b]]]);
    }
  }
}
assert.equal(good,2);
ids.swap.events.click();
assert.match(ids.status.textContent,/The edges still match\./);
ids.reflect.events.click();
assert.match(ids.status.textContent,/All 21 distances/);
console.log("Quiet Moth: 8 relabelings, "+distances+" distance comparisons, and both shortcuts checked.");
