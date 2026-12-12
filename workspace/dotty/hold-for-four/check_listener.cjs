"use strict";
const {readFileSync}=require("node:fs");
const assert=require("node:assert/strict");
const vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const html=readFileSync("listen.html","utf8");
assert.doesNotMatch(html,/<audio[^>]*\bautoplay\b|<script[^>]*src=|<link\b/);
const src=html.match(/src="data:audio\/mpeg;base64,([^"]+)"/)[1];
assert.deepEqual(Buffer.from(src,"base64"),readFileSync("the-missing-fourth.mp3"));
const readout=JSON.parse(execFileSync(process.argv[2]||"python3",["-B","-c",
  "import json; from desk import SCORE,RULES; print(json.dumps([RULES[y] for x,y in SCORE]))"],{encoding:"utf8"}));
for(const [i,rule] of readout.entries()){
  assert.ok(html.includes(`id="rule-${i}">${rule}</small>`));
  assert.ok(html.includes(`Cue phrase ${i+1} · ${i*2.5} s</button>`));
}
const ev={};
const controls=Object.fromEntries(Array.from(html.matchAll(/\bid="([^"]+)"/g),m=>[m[1],{
  attr:{}, textContent:"", disabled:false,
  addEventListener(name,fn){ev[m[1]+":"+name]=fn;},
  setAttribute(k,v){this.attr[k]=v;},
  removeAttribute(k){delete this.attr[k];}
}]));
let pauses=0;
const tape=Object.assign(controls.tape,{readyState:0,currentTime:0,pause(){pauses++;},play(){assert.fail("Auto-play");}});
const fire=(id,event)=>ev[id+":"+event]();
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document:{getElementById:id=>controls[id]}});
fire("cue-0","click");fire("cue-5","click");fire("tape","timeupdate");
assert.equal(tape.currentTime,0);
assert.match(controls.position.textContent,/Phrase 6/);
tape.readyState=1;fire("tape","loadedmetadata");assert.equal(tape.currentTime,12.5);
for(let i=0;i<6;i++){
  fire("cue-"+i,"click");assert.equal(tape.currentTime,i*2.5);
  for(let j=0;j<4;j++){
    tape.currentTime=(i*4+j)*.625;
    fire("tape","timeupdate");
    assert.equal(controls.position.textContent,`Phrase ${i+1} · Beat ${j+1} of 4`+(j===3?" · Your reply":""));
    assert.equal("data-gap" in controls.position.attr,j===3);
    const active=Array.from({length:6},(_,n)=>n).filter(n=>"aria-current" in controls["phrase-"+n].attr);
    assert.deepEqual(active,[i]);
  }
}
assert.equal(pauses,8);
tape.currentTime=15;fire("tape","ended");assert.equal(controls.position.textContent,"End of the card");
assert.equal("data-gap" in controls.position.attr,false);
fire("tape","error");assert.match(controls.note.textContent,/still readable/);
for(let i=0;i<6;i++) assert.equal(controls["cue-"+i].disabled,true);
fire("cue-4","click");assert.equal(tape.currentTime,15);
console.log("The Missing Fourth: exact MP3, six cues, 24 beat boundaries, paused jumps and error fallback checked.");
