"use strict";
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");
const html = fs.readFileSync(path.join(__dirname,"play.html"),"utf8");
const nodes = new Map();
let focus;
function element() {
  return {
    textContent:"", innerHTML:"", attributes:{}, children:[], disabled:false, open:false,
    append(child){ this.children.push(child); },
    replaceChildren(...children){this.children=children;},
    setAttribute(key,val){this.attributes[key]=val;},
    classList:{toggle(){}},
    focus(){focus=this;},
  };
}
function get(id){if(!nodes.has(id))nodes.set(id,element()); return nodes.get(id);}
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{
  document:{getElementById:get,createElement:element}
});
const examples=[
  {lanes:[[0,3],[1,4],[0,5]], shifts:[1,1,2], target:132, winner:5},
  {lanes:[[0,2,6],[1,3,6],[1,4,7],[0,4,8]], shifts:[1,2,1,2], target:407, winner:7},
];
function expected({lanes,shifts},mask){
  return lanes.reduce((out,times,i)=>{
    const bits=times.reduce((v,t)=>v|(1<<t),0);
    return out ^ (bits << ((mask>>i&1) ? shifts[i] : 0));
  },0);
}
function actual(){
  const bell=get("board").innerHTML.match(/<tr><th scope="row">Bell<\/th>(.*?)<\/tr>/)[1];
  const cells=Array.from(bell.matchAll(/aria-label="(Ring|Quiet)(, mismatch)?"/g));
  assert.equal(cells.length,11);
  return cells.reduce(([mask,diff],m,i)=>[mask|(m[1]==="Ring"?1<<i:0),diff|(m[2]?1<<i:0)],[0,0]);
}
function compare(example, mask){
  const x=expected(example,mask);
  assert.deepEqual(actual(),[x,x^example.target]);
  assert.equal(get("status").textContent.startsWith("Delivered."),mask===example.winner);
}
let states=0, toggles=0;
examples.forEach((example,ri)=>{
  get("rounds").children[ri].onclick();
  const levers=get("levers").children, n=levers.length, undo=get("undo"),reset=get("reset");
  assert.equal(n,example.lanes.length);
  for(let mask=0;mask<(1<<n);mask++){
    if(!reset.disabled) reset.onclick();
    assert.equal(undo.disabled,true);
    for(let i=0;i<n;i++) if(mask>>i&1) levers[i].onclick();
    compare(example,mask);states++;
    for(let i=0;i<n;i++){
      levers[i].onclick();
      assert.equal(levers[i].attributes["aria-pressed"],String(!(mask>>i&1)));
      compare(example,mask^(1<<i));
      undo.onclick();
      compare(example,mask);
      toggles++;
    }
    if(mask) {reset.onclick();compare(example,0);assert.equal(focus,levers[0]);}
  }
});
console.log(states+" lever settings and "+toggles+" toggle/undo pairs match the independent beat-mask model.");
