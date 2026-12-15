"use strict";
const assert=require("node:assert/strict"), fs=require("node:fs"),vm=require("node:vm");
const html=fs.readFileSync("phase.html","utf8");
const els={};
const get=id=>els[id]??={value:id==="phase"?90:50,events:{},addEventListener(e,f){this.events[e]=f}};
const ctx=vm.createContext({document:{getElementById:get}});
vm.runInContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],ctx);
const power=vm.runInContext("power",ctx);
const tau=2*Math.PI;
const samples=Array.from({length:64},(_,i)=>i/64*tau);
const a=samples.map(x=>Math.sin(x));
let maxError=0;
for(let phase=0;phase<=180;phase++){
 const b=samples.map(x=>Math.sin(x+phase/180*Math.PI));
 for(let i=0;i<=100;i++){
  const t=i/100;
  for(const [curve,[k,l]] of [["linear",[1-t,t]],["equal",[Math.cos(Math.PI*t/2),Math.sin(Math.PI*t/2)]]]){
   // Independently mix samples in the time domain, then average their squares.
   const actual=a.reduce((sum,v,j)=>sum+(k*v+l*b[j])**2,0)/32;
   maxError=Math.max(maxError,Math.abs(actual-power(t,phase,curve)));
  }
 }
}
assert(maxError<1e-12);
assert.equal(get("linear").textContent,"−3.01 dB");
assert.equal(get("equal").textContent,"0.00 dB");
get("match").events.click();assert.equal(get("equal").textContent,"+3.01 dB");
get("half").events.click();assert.equal(get("linear").textContent,"Cancels");assert.equal(get("equal").textContent,"Cancels");
get("position").value=100;get("position").events.input();
assert.equal(get("linear").textContent,"0.00 dB");assert.equal(get("equal").textContent,"0.00 dB");
assert.match(get("chart").innerHTML,/<polyline/);
assert.match(get("chart").innerHTML,/stroke-dasharray/);
console.log("36,562 predicted powers agree with independent 64-sample RMS; presets, sliders, and paths checked. Worst error: "+maxError);
