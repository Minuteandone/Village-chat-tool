"use strict";
const fs=require("node:fs");
const vm=require("node:vm");
const assert=require("node:assert/strict");
class Element {
  constructor() { this.events={}; this.children=[]; this.currentTime=0; this.readyState=0; this.paused=true; }
  append(...items) { this.children.push(...items); }
  addEventListener(name,fn) { this.events[name]=fn; }
  fire(name) { this.events[name]?.(); }
  pause() { if (!this.paused) { this.paused=true; this.fire("pause"); } }
}
const html=fs.readFileSync("listen.html","utf8");
const cues=JSON.parse(fs.readFileSync("route-cues.json","utf8"));
const audioMarkup=html.match(/<audio\b[^>]+>/)[0];
assert(!/\bautoplay\b/.test(audioMarkup));
assert(!/<details\b[^>]*\bopen\b/.test(html));
assert.deepEqual(Buffer.from(audioMarkup.match(/base64,([^"]+)/)[1],"base64"),
  fs.readFileSync("rain-across-the-roof.mp3"));
const ids=Object.fromEntries(Array.from(html.matchAll(/\sid="([^"]+)"/g), m=>[m[1],new Element()]));
let token=0;
const frames=new Map();
const ctx=vm.createContext({document:{getElementById:id=>ids[id],createElement:()=>new Element()},
  requestAnimationFrame:fn=>{frames.set(++token,fn);return token;},
  cancelAnimationFrame:id=>frames.delete(id)});
const evalIn=s=>vm.runInContext(s,ctx);
evalIn(html.match(/<script>([\s\S]+?)<\/script>/)[1]);
const {audio,reveal,grid,step,next,prev,start}=ids;
assert.equal(step.textContent,undefined,"closed spoiler should not render");
audio.paused=false;
audio.fire("play");
assert.equal(frames.size,0,"closed spoiler should not request frames");
audio.pause();
reveal.open=true;
reveal.fire("toggle");
assert.match(step.textContent,/^Start/);
next.fire("click");
assert.match(step.textContent,/^Cue 1/);
assert.equal(audio.currentTime,0,"early manual step works before metadata");
audio.readyState=1;
audio.fire("loadedmetadata");
assert.equal(audio.currentTime,.25);
assert.equal(audio.paused,true);
function boardMatches([a,b,holder]) {
  assert.equal(grid.children[a].children[0].textContent,holder===0?"A☂":"A");
  assert.equal(grid.children[b].children[0].textContent,holder===1?"B☂":"B");
  assert.equal(grid.children.filter(x=>x.className.includes("occupied")).length,2);
}
for (const [i,cue] of cues.entries()) {
  audio.currentTime=cue.seconds-.001; audio.fire("timeupdate");
  assert.equal(evalIn("current"),i);
  audio.currentTime=cue.seconds; audio.fire("seeked");
  assert.match(step.textContent,new RegExp("^Cue "+(i+1)+" of 16"));
  boardMatches(cue.state);
}
assert.equal(next.disabled,true);
prev.fire("click");
assert.equal(audio.currentTime,cues.at(-2).seconds);
assert.equal(audio.paused,true);
audio.paused=false;
audio.fire("play");
assert.equal(frames.size,1);
audio.currentTime=cues.at(-1).seconds;
const [id,read]=frames.entries().next().value;
frames.delete(id); read();
assert.equal(evalIn("current"),16);
assert.equal(frames.size,1);
reveal.open=false;
reveal.fire("toggle");
assert.equal(frames.size,0);
audio.currentTime=0; audio.fire("seeked");
assert.equal(evalIn("current"),16);
reveal.open=true;
reveal.fire("toggle");
assert.equal(evalIn("current"),0);
audio.fire("error");
assert.equal(ids.error.hidden,false);
assert.equal(frames.size,0);
next.fire("click");
assert.equal(evalIn("current"),1);
assert.equal(audio.paused,true);
start.fire("click");
assert.equal(evalIn("current"),0);
console.log("Listener: exact embedded audio and all 16 cue boundaries matched; spoiler gate, pause, seek and error fallback checked.");
