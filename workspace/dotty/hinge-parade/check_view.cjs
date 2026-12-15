"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const read=f=>fs.readFileSync(__dirname+"/"+f);
const page=read("listen.html").toString(),data=JSON.parse(read("timing.json"));
assert.deepEqual(Buffer.from(page.match(/src="data:audio\/mpeg;base64,([^"]+)"/)[1],"base64"),read("hinge-parade.mp3"));
assert(!/<audio\b[^>]*autoplay/.test(page));
const pitches="C5 Bb4 A4 G4 F4 E4 D4".split(" ");
const plotted=[...page.matchAll(/<(rect|circle) class="(wood|glass)" data-tick="(\d+)" data-pitch="([^"]+)" (?:c?x)="([^"]+)" (?:c?y)="([^"]+)"/g)];
assert.equal(plotted.length,32);
plotted.forEach(([,tag,voice,tick,pitch,x,y],i)=>{
  assert.deepEqual({tick:+tick,pitch,voice:voice[0].toUpperCase()+voice.slice(1)},data.notes[i]);
  assert.equal(tag,voice==="wood"?"rect":"circle");
  assert.equal(+x+(tag==="rect"?4.5:0),44.5+15*(tick%24));
  assert.equal(+y+(tag==="rect"?4.5:0),37+15*pitches.indexOf(pitch));
});
const taps=[...page.matchAll(/data-tap="(\d+)"/g)].map(m=>+m[1]);
assert.deepEqual(taps,data.taps.concat(data.taps));
const el=()=>({events:{},paused:true,ended:false,duration:NaN,currentTime:0,error:null,attrs:{},
  addEventListener(e,h){this.events[e]=h;},setAttribute(k,v){this.attrs[k]=v;},
  classList:{toggle(k,b){this[k]=b;}},
  play(){if(this.promise)return this.promise;this.paused=false;this.events.play();return Promise.resolve();}
});
const nodes={},frames=[];
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0],{
  document:{getElementById:k=>nodes[k]??=el()},requestAnimationFrame(f){return frames.push(f);}
});
const audio=nodes.audio,first=nodes["play-first"],swap=nodes["play-swap"],status=nodes.status;
const cursor=i=>nodes["cursor-"+i].attrs;
(async()=>{
  assert(audio.paused&&first.disabled&&swap.disabled);
  audio.duration=14.85;audio.events.loadedmetadata();
  assert(!first.disabled&&!swap.disabled);
  swap.onclick();
  assert.equal(audio.currentTime,7.2);
  assert.equal(cursor(0).visibility,"hidden");
  assert.equal(cursor(1).transform,"translate(37.000 0)");
  assert.equal(frames.length,1);
  audio.currentTime=8.1;frames.shift()();
  assert.equal(cursor(1).transform,"translate(82.000 0)");
  audio.currentTime=14.85;audio.events.timeupdate();
  assert.equal(cursor(1).transform,"translate(397.000 0)");
  audio.paused=true;audio.ended=true;audio.events.ended();frames.shift()();
  assert.equal(frames.length,0);
  assert.match(status.textContent,/finished/);
  audio.currentTime=3.6;audio.events.seeked();
  assert.equal(cursor(0).transform,"translate(217.000 0)");
  audio.ended=false;
  let reject;audio.promise=new Promise((_,r)=>{reject=r;});swap.onclick();
  audio.promise=null;first.onclick();reject(Error("old"));
  await Promise.resolve();
  assert.match(status.textContent,/First pass/);
  assert.equal(audio.currentTime,0);
  audio.error=true;audio.events.error();
  assert(first.disabled&&swap.disabled);
  assert.match(status.textContent,/could not load/);
  console.log("32 note shapes, 20 taps, exact MP3, cue, playhead, and audio fallback checked.");
})().catch(e=>{console.error(e);process.exitCode=1;});
