"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs"),vm=require("node:vm");
const page=fs.readFileSync("listen.html","utf8");
const files=["recorded-cue.mp3","matinee.mp3"];
const payloads=[...page.matchAll(/src="data:audio\/mpeg;base64,([^"]+)"/g)];
assert.equal(payloads.length,2);
for(const [i,file] of files.entries())
  assert.deepEqual(Buffer.from(payloads[i][1],"base64"),fs.readFileSync(file));
assert(!/<audio\b[^>]*autoplay/.test(page));
class Element {
  constructor(){
    this.events={};this.paused=true;this.ended=false;
    this.readyState=0;this.disabled=true;this.duration=NaN;this.currentTime=0;this.starts=0;
  }
  addEventListener(name,fn){this.events[name]=fn;}
  querySelector(){return this.source;}
  play(){
    this.starts++;
    if(this.deferred)return this.deferred;
    this.paused=false;
    this.events.play();
    return Promise.resolve();
  }
  pause(){this.paused=true;this.events.pause();}
}
const ids=Object.fromEntries(["a","b","cue-a","cue-b","status"].map(k=>[k,new Element()]));
for(const k of ["a","b"])ids[k].source=new Element();
ids.b.readyState=1;
ids.b.duration=3.60;
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0],{document:{getElementById:k=>ids[k]}});
(async()=>{
  assert.equal(ids.a.starts+ids.b.starts,0);
  assert.equal(ids["cue-a"].disabled,true);
  assert.equal(ids["cue-b"].disabled,false);
  ids.a.duration=3.60;
  ids.a.events.loadedmetadata();
  assert.equal(ids["cue-a"].disabled,false);
  await ids["cue-a"].events.click();
  assert.equal(ids.a.currentTime,2.05);
  assert.equal(ids.a.paused,false);
  await ids["cue-b"].events.click();
  assert.equal(ids.b.currentTime,2.05);
  assert.equal(ids.a.paused,true);
  assert.equal(ids.b.paused,false);
  await ids.a.play();
  assert.equal(ids.b.paused,true);
  ids.b.events.play(); // A queued event for an already-paused native control.
  assert.match(ids.status.textContent,/Playing A/);
  ids.a.pause();
  let reject;
  ids.a.deferred=new Promise((_,r)=>{reject=r;});
  const old=ids["cue-a"].events.click();
  await ids["cue-b"].events.click();
  reject(new Error("stale"));
  await old;
  assert.match(ids.status.textContent,/Playing B/);
  ids.b.paused=ids.b.ended=true;
  ids.b.events.ended();
  assert.match(ids.status.textContent,/finished/);
  ids.a.source.events.error();
  assert.equal(ids["cue-a"].disabled,true);
  assert.match(ids.status.textContent,/could not load/);
  console.log("The Third Knock: exact audio, matched start, mutual pause, stale rejection, end and error passed.");
})().catch(e=>{console.error(e);process.exitCode=1;});
