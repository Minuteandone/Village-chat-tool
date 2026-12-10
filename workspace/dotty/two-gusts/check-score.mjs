import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {readFileSync} from "node:fs";
import vm from "node:vm";

const root=new URL(".",import.meta.url);
const py=spawnSync("python3",["-B","build-score.py","--check"],{cwd:root,encoding:"utf8"});
assert.equal(py.status,0,py.stderr);
const html=readFileSync(new URL("wind-duet/score.html",root),"utf8");
const mp3=readFileSync(new URL("wind-duet/when-the-wind-agrees.mp3",root));
const embedded=html.match(/src="data:audio\/mpeg;base64,([^"]+)"/)[1];
assert.deepEqual(Buffer.from(embedded,"base64"),mp3);
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];

class El{
  attrs={}; children=[]; listeners={}; dataset={}; currentTime=0;
  paused=true; error=null; ended=false;
  setAttribute(k,v){this.attrs[k]=v;}
  append(...kids){this.children.push(...kids);}
  replaceChildren(...kids){this.children=kids;}
  addEventListener(k,fn){this.listeners[k]=fn;}
  emit(k){this.listeners[k]?.();}
}
const nodes=new Map(), frames=new Map();
let frameId=0;
const get=id=>{if(!nodes.has(id))nodes.set(id,new El());return nodes.get(id);};
vm.runInNewContext(script,{document:{getElementById:get,createElement:()=>new El()},
  requestAnimationFrame:f=>{frames.set(++frameId,f);return frameId;},
  cancelAnimationFrame:i=>frames.delete(i)});
const audio=get("audio"), jumps=get("jumps").children;
const rows=()=>get("paths").children.map(section=>section.children[1].children);
assert.equal(get("scene").textContent,"Empty garden");
assert.equal(rows().flat().filter(li=>li.dataset.active).length,0);
audio.paused=false;audio.emit("play");assert.equal(frames.size,1);
audio.currentTime=.36;
const [next,run]=frames.entries().next().value;frames.delete(next);run();
assert.deepEqual(rows().map(r=>r.findIndex(li=>li.dataset.active)),[0,0]);
audio.paused=true;audio.emit("pause");assert.equal(frames.size,0);
for(const [scene, landing] of [[0,1.96],[1,5.56],[2,9.16]]){
  for(const [k,sec] of [[0,landing-1.60],[1,landing-.91],[2,landing]]){
    audio.currentTime=sec-.002;audio.emit("seeking");
    assert.deepEqual(rows().map(r=>r.findIndex(li=>li.dataset.active)),[k-1,k-1]);
    audio.currentTime=sec;audio.emit("seeked");
    assert.deepEqual(rows().map(r=>r.findIndex(li=>li.dataset.active)),[k,k]);
    assert.equal(jumps[scene].attrs["aria-pressed"],true);
  }
}
jumps[1].onclick();assert.equal(audio.currentTime,5.56);
assert.equal(get("readout").textContent,"The voices split into F4 and A4.");
assert.equal(rows()[0][2].children[0].textContent,"F4 · blocked");
audio.error={code:3};audio.emit("error");assert.equal(get("media-error").hidden,false);
jumps[2].onclick();audio.emit("timeupdate");
assert.equal(get("readout").textContent,"The voices meet on A4.");
console.log("Wind score: exact MP3, nine cue boundaries, three scene jumps, pause and silent fallback passed.");
