"use strict";
const fs=require("node:fs"), path=require("node:path"), vm=require("node:vm");
const assert=require("node:assert/strict");
const read=n=>fs.readFileSync(path.join(__dirname,n));
const html=read("listen.html").toString();
assert(read("counterweight.mp3").equals(Buffer.from(html.match(/data:audio\/mpeg;base64,([^"]+)/)[1],"base64")));
const max=Number(html.match(/max="([\d.]+)"/)[1]);
assert.equal(max,15.197);
const entries=[["cord",0],["bell",3.5],["cord",7],["bell",10.5],["cord",14],["bell",14.25],["bell",17.5],["cord",17.75],["cord",21],["bell",21]];
const expected=entries.flatMap(([side,t])=>[0,.5,1.5,2,3].map((delta,i)=>({
  x:18+804*(t+delta)*60/106/max,
  pitch:(side==="cord"?[66,70,72,69,73]:[80,76,74,77,73])[i],side
})));
const marks=[...html.matchAll(/<rect class="bar (cord|bell)" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="4" data-pitch="(\d+)"/g)];
assert.equal(marks.length,50);
for(const [,side,x,y,w,pitch] of marks){
  const found=expected.findIndex(k=>k.side===side&&k.pitch===Number(pitch)&&Math.abs(k.x-Number(x))<.000501);
  assert(found>=0);expected.splice(found,1);
  assert(Math.abs(Number(y)-(110-(Number(pitch)-73)*12.8-(side==="cord"?4:0)))<.000501);
  assert(Number(w)>0);
}
assert.equal(expected.length,0);
class El{
  constructor(){this.events={};this.attrs={};this.dataset={};this.value="0";this.textContent="";}
  addEventListener(k,f){this.events[k]=f}
  fire(k){this.events[k]()}
  setAttribute(k,v){this.attrs[k]=v}
}
const o=Object.fromEntries(["audio","scrub","readout","head","status"].map(id=>[id,new El()]));
const buttons=[...html.matchAll(/data-at="([\d.]+)"/g)].map(m=>{const b=new El();b.dataset.at=m[1];return b});
assert.deepEqual(buttons.map(b=>Number(b.dataset.at)),[0,7.925,11.887]);
const a=o.audio,s=o.scrub;
let frames=0,stops=0;
Object.assign(a,{readyState:0,currentTime:0,paused:true,pause(){this.paused=true;if(this.events.pause)this.fire("pause")}});
s.max=max;
const script=html.match(/<script>([\s\S]+?)<\/script>/)[1];
vm.runInNewContext(script,{document:{getElementById:k=>o[k],querySelectorAll:()=>buttons},
  requestAnimationFrame:()=>++frames,cancelAnimationFrame:()=>stops++});
buttons[2].fire("click");
assert.equal(a.currentTime,0);assert.equal(o.readout.textContent,"11.89 s");assert(a.paused);
a.fire("timeupdate");assert.equal(o.readout.textContent,"11.89 s");
a.readyState=1;a.fire("loadedmetadata");assert.equal(a.currentTime,11.887);
for(const b of buttons){b.fire("click");assert.equal(a.currentTime,Number(b.dataset.at));assert(a.paused)}
for(let i=0;i<=200;i++){
  const t=max*i/200;s.value=String(t);s.fire("input");
  assert.equal(a.currentTime,t);
  assert.equal(o.head.attrs.x1,(18+804*i/200).toFixed(3));
}
a.currentTime=7.2;a.paused=false;a.fire("play");
assert.equal(o.readout.textContent,"7.20 s");assert.equal(frames,1);
a.fire("ended");assert.equal(o.head.attrs.x1,"822.000");assert(stops>0);
a.fire("error");s.value="3";s.fire("input");
assert.equal(o.readout.textContent,"3.00 s");assert.match(o.status.textContent,/can still be scrubbed/);
console.log("Exact MP3, all 50 note marks, all three jump cues, 201 silent scrubs, delayed metadata and audio error passed.");
