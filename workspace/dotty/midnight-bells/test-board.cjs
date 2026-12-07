"use strict";
const assert=require("node:assert/strict"), fs=require("node:fs"), path=require("node:path");
const vm=require("node:vm"), {execFileSync}=require("node:child_process");
const html=fs.readFileSync(path.join(__dirname,"play.html"),"utf8");
assert.equal(execFileSync(process.execPath,[path.join(__dirname,"render.cjs")],{encoding:"utf8"}),html);
assert.doesNotMatch(html,/<script\s+src|<link\s|\bfetch\(/i);
function el(){
  return {children:[],attrs:{},handlers:{},disabled:false,textContent:"",
    append(...n){this.children.push(...n)},setAttribute(k,v){this.attrs[k]=v},
    addEventListener(k,fn){this.handlers[k]=fn},click(){if(!this.disabled)return this.handlers.click()}};
}
const nodes=new Map([...html.matchAll(/id="([^"]+)"/g)].map(([,id])=>[id,el()]));
const $=id=>nodes.get(id), d={getElementById:$,createElement:el};
let clock=null, tones=[];
class Audio {
  constructor(){this.currentTime=1;this.destination={};this.state="suspended";}
  async resume(){this.state="running";}
  createOscillator(){
    return {frequency:{},connect(){},disconnect(){},start(){tones.push(this.frequency.value)},stop(){}};
  }
  createGain(){return {gain:{setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){},disconnect(){}};}
}
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{
  document:d,window:{AudioContext:Audio},setInterval(fn,ms){assert.equal(ms,320);clock=fn;return 43},
  clearInterval(id){assert.equal(id,43);clock=null},
});
const cards=$("bells").children;
const switchAt=i=>cards[i].children[2];
const summary=()=>$("summary").textContent;
const note=()=>$("detail").textContent;
assert.equal(cards.length,7);
const independent=["BD","CE","DA","EF","FA","GC","AB"];
function fullWalk(bell,enabled,steps){
  const bits=[...enabled].map(Number), log=[];
  for(let i=0;i<steps;i++){
    assert.equal(summary(),"Next: "+bell+" · "+i+" "+(i===1?"ring":"rings"));
    const outgoing=bell.charCodeAt(0)-65;
    for(let j=0;j<7;j++) assert.equal(switchAt(j).textContent,"Cord "+bits[j]+" → "+independent[j][bits[j]]);
    log.push(bell);bell=independent[outgoing][bits[outgoing]];
    bits[outgoing]=1-bits[outgoing];
    $("ring").click();
    assert.equal($("history").textContent,log.slice(-24).join(" "));
  }
}
async function tests(){
  fullWalk("A","0000000",490);
  assert.match(note(),/First repeat at ring 490.*Lead-in: 0.*Loop: 490/);
  assert.equal($("run").disabled,true);
  assert.deepEqual(tones,[]);
  $("lead").click();fullWalk("F","1001010",495);
  assert.match(note(),/First repeat at ring 495.*Lead-in: 5.*Loop: 490/);
  $("lead").click();$("sprint").click();
  assert.match(note(),/495.*Lead-in: 5.*Loop: 490/);
  $("default").click();
  switchAt(0).click();$("ring").click();
  assert.equal(summary(),"Next: D · 1 ring");
  $("starter").value="B";$("starter").handlers.change();
  assert.equal(summary(),"Next: B · 0 rings");
  $("run").click();
  assert.equal(summary(),"Next: C · 1 ring");
  assert.equal($("ring").disabled,true);
  clock();$("run").click();
  assert.equal(clock,null);assert.equal(summary(),"Next: D · 2 rings");
  await $("sound").click();assert.equal($("sound").textContent,"Sound on");
  $("default").click();$("ring").click();
  assert.deepEqual(tones,[293.66,293.66*2.009,293.66*3.982]);
  await $("sound").click();$("ring").click();assert.equal(tones.length,3);
  console.log("Verified both full walks, all switches, fast repeat, pause, and opt-in tone scheduling.");
}
tests().catch(e=>{console.error(e);process.exitCode=1;});
