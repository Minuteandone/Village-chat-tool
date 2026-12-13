"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const reads = f => fs.readFileSync(path.join(__dirname,f));
const html = reads("listen.html").toString();
assert.doesNotMatch(html,/\bautoplay\b|(?:src|href)="https?:/i);
for (const [id,name] of [["boat","from-the-boat"],["museum","museum-speaker"]]) {
  const content = html.match(new RegExp(id+'-audio" preload="auto" src="data:audio/mpeg;base64,([A-Za-z0-9+/=]+)"'))[1];
  assert.deepEqual(Buffer.from(content,"base64"),reads(name+".mp3"));
}
for(const title of ["At the slip","In the cut","After the crossing"]) assert.ok(html.includes("<h3>"+title+"</h3>"));
const registry = Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(m => [m[1], {
  fns:{},paused:true,plays:0, currentTime:0, ended:false, disabled:m[1]==="stop",
  addEventListener(event,fn){this.fns[event]=fn;},
  emit(event){this.fns[event]?.();},
  pause(){this.paused=true;},
  play(){
    this.paused=false;
    this.plays++;
    this.ended=false;
    return new Promise((resolve,reject)=>{this.reject=reject;});
  }
}]));
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{
  document:{getElementById:id=>registry[id]}
});
const [boat,museum]=["boat-audio","museum-audio"].map(i=>registry[i]);
const choose = (name,t) => {registry.cue.value=t;registry[name].emit("click");};
(async ()=>{
  assert.equal(boat.plays+museum.plays,0);
  for (const t of [0,.70,2.07]) for(const id of ["boat","museum"]) {
    choose(id,t);
    const current=id==="boat"?boat:museum, other=id==="boat"?museum:boat;
    assert.equal(current.currentTime,t);
    assert.equal(current.paused,false);
    assert.equal(other.paused,true);
  }
  choose("boat",.70);
  const stale = boat.reject;
  choose("museum",.70);
  stale(new Error("older interrupted take"));
  boat.ended=true; boat.emit("ended");
  await Promise.resolve();
  assert.match(registry.status.textContent,/Museum speaker.*0\.70/);
  assert.equal(museum.paused,false);
  museum.ended=true;museum.emit("ended");
  assert.equal(registry.stop.disabled,true);
  assert.match(registry.status.textContent,/finished/);
  choose("boat",0); registry.stop.emit("click");
  assert.equal(boat.paused,true);
  assert.equal(museum.paused,true);
  assert.match(registry.status.textContent,/Stopped/);
  choose("boat",0);boat.reject(new Error("blocked"));
  await Promise.resolve();
  assert.match(registry.status.textContent,/could not play/);
  choose("museum",0);
  museum.error={code:4};museum.emit("error");
  assert.match(registry.status.textContent,/cue notes still work/);
  console.log("Echo Boat: both MP3 embeds match, all six starts seek correctly, and switch/stop/end/error behavior passed.");
})().catch(error=>{console.error(error);process.exitCode=1;});
