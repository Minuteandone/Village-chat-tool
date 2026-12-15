"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const page=fs.readFileSync("listen.html","utf8");
const payload=page.match(/<script id="clips" type="application\/json">([\s\S]*?)<\/script>/)[1];
const src=page.match(/<script>([\s\S]*?)<\/script>/)[1];
const clips=JSON.parse(payload);
assert.deepEqual(clips.starts,[0,2.25,4.5]);assert.equal(clips.duration,6.5);
["linear.mp3","equal-power.mp3"].forEach((name,i)=>assert.deepEqual(Buffer.from(clips.files[i],"base64"),fs.readFileSync(name)));
function fixture(enabled=true,duration=6.5){
 let audio;
 const elements={};
 const get=id=>elements[id]??=(id==="clips"?{textContent:payload}:{value:"0",disabled:false,attributes:{},events:{},
   setAttribute(k,v){this.attributes[k]=v},addEventListener(k,f){this.events[k]=f}});
 class Context{
   constructor(){audio=this;this.currentTime=10;this.destination={};this.starts=[];this.gains=[]}
   async resume(){}
   async decodeAudioData(buffer){assert.equal(buffer.byteLength,fs.statSync("linear.mp3").size);return {duration}}
   createGain(){const n={gain:{cancelScheduledValues(){},setTargetAtTime(v,t,tc){n.target=[v,t,tc]},setValueAtTime(v){n.value=v}},connect(){},disconnect(){}};this.gains.push(n);return n}
   createBufferSource(){const ctx=this;return {connect(){},disconnect(){},start(...args){ctx.starts.push({node:this,args})},stop(){this.stopped=true}}}
 }
 vm.runInNewContext(src,{document:{getElementById:get},window:enabled?{AudioContext:Context}:{},atob:s=>Buffer.from(s,"base64").toString("latin1"),requestAnimationFrame:()=>1,cancelAnimationFrame(){}});
 return {get,click:id=>get(id).events.click(), audio:()=>audio};
}
(async()=>{
 const f=fixture();f.click("octave");assert.equal(f.get("seek").value,"2.25");
 await f.click("play");
 const a=f.audio();
 assert.deepEqual(a.starts.map(x=>x.args),[[10.025,2.25,4.25],[10.025,2.25,4.25]]);
 a.currentTime=10.525;f.click("equal");assert.equal(a.starts.length,2);
 assert.deepEqual(a.gains.map(x=>x.target),[[0,10.525,.004],[1,10.525,.004]]);
 assert.equal(f.get("equal").attributes["aria-pressed"],"true");
 await f.click("play");assert.equal(f.get("seek").value,"2.75");
 await f.click("play");assert.equal(a.starts[2].args[1],2.75);
 assert.deepEqual(a.gains.map(x=>x.value),[0,1]);
 f.click("invert");assert.equal(a.starts[4].args[1],4.5);assert.equal(a.starts[2].node.stopped,true);
 a.starts[2].node.onended();assert.equal(f.get("play").textContent,"Pause");
 a.starts[4].node.onended();assert.equal(f.get("seek").value,"6.50");
 assert.equal(f.get("play").textContent,"Play");
 f.click("rewind");assert.equal(f.get("seek").value,"0.00");
 for(const bad of [fixture(false),fixture(true,5.9)]){
   await bad.click("play");assert.equal(bad.get("fallback").hidden,false);
   assert.equal(bad.get("fa").src,"data:audio/mpeg;base64,"+clips.files[0]);
   assert.equal(bad.get("fb").src,"data:audio/mpeg;base64,"+clips.files[1]);
 }
 console.log("Both MP3 embeds, three case cues, shared playback clock, curve handoff, pause/resume, and fallback verified in simulation.");
})().catch(err=>{console.error(err);process.exitCode=1});
