import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
import {execFileSync} from "node:child_process";
const read=name=>readFileSync(new URL(name,import.meta.url));
const html=read("listen.html").toString("utf8");
assert.deepEqual(execFileSync(process.execPath,[new URL("build-player.mjs",import.meta.url).pathname]),read("listen.html"));
const payloads=[...html.matchAll(/src="data:audio\/mpeg;base64,([A-Za-z0-9+/=]+)"/g)].map(m=>m[1]);
assert.deepEqual(payloads,["latched","open"].map(n=>read(n+".mp3").toString("base64")));
assert.doesNotMatch(html,/\b(?:src|href)="(?:https?:|\/\/)|@import/);
class Element {
  events={};paused=true;ready=true;t=0;
  addEventListener(name,f){this.events[name]=f;}
  emit(name){this.events[name]?.();}
  get currentTime(){return this.t;}
  set currentTime(t){
    if(!this.ready)throw Error("Not ready");
    this.t=t;
  }
  play(){this.paused=false;this.emit("play");return Promise.resolve();}
  pause(){this.paused=true;}
}
const id=["latched","open","latched-turn","open-turn","status"];
const [a,b,c,d,s]=id.map(()=>new Element());
const document={getElementById:name=>[a,b,c,d,s][id.indexOf(name)]};
runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document});
c.emit("click");assert.equal(a.currentTime,5.15);
assert.equal(a.paused,false);assert.equal(b.paused,true);
assert.equal(s.textContent,"Latched ending playing.");
d.emit("click");assert.equal(b.currentTime,5.15);
assert.equal(b.paused,false);assert.equal(a.paused,true);
a.emit("play");assert.equal(b.paused,false); // Stale play from the paused side.
b.emit("ended");assert.equal(s.textContent,"Open ending finished.");
a.ready=false;a.t=0;c.emit("click");assert.equal(a.currentTime,0);
a.ready=true;a.emit("loadedmetadata");assert.equal(a.currentTime,5.15);
b.play=()=>Promise.reject(new Error("Browser did not play"));
d.emit("click");
await Promise.resolve();assert.match(s.textContent,/native play control/);
console.log("Byte-identical MP3 embeds, exact rebuild, cue and media controls passed mock checks.");
