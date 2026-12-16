"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync("listen.html","utf8"), receipt=require("./timing.json");
const encoded=[...html.matchAll(/src="data:audio\/flac;base64,([^"]+)"/g)];
assert.equal(encoded.length,2);
for(const [i,name] of ["room-stereo","one-speaker"].entries()){
 assert.deepEqual(Buffer.from(encoded[i][1],"base64"),fs.readFileSync(name+".flac"));
}
const marks=[...html.matchAll(/class="tick" style="left:([\d.]+)%"/g)].map(x=>Math.round(+x[1]*receipt.frames/100));
assert.deepEqual(marks,receipt.tap_frames);
const storage={},make=()=>({
 events:{},style:{},attrs:{},readyState:0,currentTime:0,paused:true,hidden:false,duration:8.25,
 addEventListener(e,f){this.events[e]=f;},emit(e){this.events[e]?.();},
 pause(){this.paused=true;},setAttribute(k,v){this.attrs[k]=v;},classList:{toggle(){}}
});
for(const k of ["room","mono","needle","desk","cursor","note","notice"])storage[k]=make();
const buttons=[make(),make()],cues=[make(),make()];
cues[0].dataset={cue:"0"};cues[1].dataset={cue:"2.9"};
const doc={getElementById:id=>storage[id],querySelectorAll:s=>s==="[data-choose]"?buttons:cues};
const clock=vm.runInNewContext(html.match(/<script id="engine">([\s\S]*?)<\/script>/)[1]+"\nclock",{document:doc});
for(let j=0;j<=8250;j++){
 const x=clock(j/1000);
 assert.equal(x.pct,100*(j/1000)/8.25);
 assert.equal(x.text,(j/1000).toFixed(2)+" / 8.25 s");
}
assert.equal(clock(NaN).t,0);assert.equal(clock(-1).t,0);assert.equal(clock(Infinity).t,0);assert.equal(clock(12).t,8.25);
const a=storage.room,b=storage.mono;a.readyState=1;
cues[1].emit("click");assert.equal(a.currentTime,2.9);
a.paused=false;buttons[1].emit("click");
assert.equal(a.paused,true);assert.equal(a.hidden,true);assert.equal(b.hidden,false);
assert.equal(b.currentTime,0);assert.match(storage.cursor.textContent,/^2.90/);
a.currentTime=4;a.emit("timeupdate");assert.match(storage.cursor.textContent,/^2.90/);
b.readyState=1;b.emit("loadedmetadata");assert.equal(b.currentTime,2.9);
b.paused=false;b.emit("play");b.currentTime=4.37;b.emit("timeupdate");
b.emit("playing");assert.match(storage.notice.textContent,/One speaker playing/);
b.paused=true;b.emit("pause");assert.match(storage.notice.textContent,/One speaker paused/);
b.paused=false;
a.paused=false;a.emit("play");assert.equal(a.paused,true);
buttons[0].emit("click");assert.equal(a.currentTime,4.37);assert.equal(b.paused,true);
cues[0].emit("click");assert.equal(a.currentTime,0);
b.emit("error");assert.doesNotMatch(storage.notice.textContent,/could not play/);
buttons[1].emit("click");assert.match(storage.notice.textContent,/One speaker could not play/);
console.log("Exact FLACs, ten source-frame marks, 8,251 clocks, and pause/deferred seek/error state passed.");
