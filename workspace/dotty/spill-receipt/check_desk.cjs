"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const read = f => fs.readFileSync(path.join(__dirname,f));
const html = read("listen.html").toString("utf8");
const audioTag = html.match(/<audio\b([^>]+)>/)[1];
assert.match(audioTag,/\bcontrols\b/);
assert.doesNotMatch(audioTag,/\bautoplay\b/);
const payload = audioTag.match(/src="data:audio\/mpeg;base64,([^"]+)"/)[1];
assert.ok(Buffer.from(payload,"base64").equals(read("three-cups.mp3")));
const expected = [0,2.5,4,6.5,8,10.5];
const labels = ["Thursday opening","Thursday ending","Friday opening","Friday ending","Monday opening","Monday ending"];
const markup = [...html.matchAll(/data-cue="([^"]+)" data-label="([^"]+)"/g)];
assert.deepEqual(markup.map(x=>Number(x[1])),expected);
assert.deepEqual(markup.map(x=>x[2]),labels);
function stub(extra={}) {
 return {
  textContent:"",attrs:{},events:{},
  addEventListener(k,fn){this.events[k]=fn},
  setAttribute(k,v){this.attrs[k]=v},
  ...extra
 };
}
const buttons = markup.map(m=>stub({dataset:{cue:m[1],label:m[2]}}));
let paused=0;
const ids = {
 player:stub({readyState:0,duration:NaN,currentTime:0,pause(){paused++},play(){throw Error("Unexpected playback")}}),
 place:stub(),status:stub(),"day-0":stub(),"day-1":stub(),"day-2":stub()
};
const audio = ids.player;
vm.runInNewContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],{
 document:{getElementById:id=>ids[id],querySelectorAll:()=>buttons}
});
const click = i=>buttons[i].events.click();
const days = ["Thursday","Friday","Monday"];
function day(index){
 assert.equal(ids.place.textContent,days[index]);
 for(let i=0;i<3;i++)assert.equal(ids["day-"+i].attrs["aria-current"],String(i===index));
}
day(0);
click(3); click(5);
assert.match(ids.status.textContent,/Waiting/);
assert.equal(audio.currentTime,0);
audio.readyState=1;
audio.events.durationchange();
assert.equal(audio.currentTime,0);
audio.duration=12.68;
audio.events.loadedmetadata();
assert.equal(audio.currentTime,10.5);
assert.match(ids.status.textContent,/Monday ending cued/);
day(2);
for(let i=0;i<6;i++){
 click(i);
 assert.equal(audio.currentTime,expected[i]);
 assert.equal(ids.status.textContent,labels[i]+" cued. Press Play.");
 day(Math.floor(i/2));
}
assert.equal(paused,8);
for(const [t,d] of [[0,0],[3.99,0],[4,1],[7.99,1],[8,2],[12.68,2]]){
 audio.currentTime=t;audio.events.timeupdate();day(d);
}
audio.currentTime=1;audio.events.seeked();day(0);
audio.duration=9;click(5);assert.equal(audio.currentTime,9);
audio.readyState=0;click(2);audio.events.error();audio.readyState=1;audio.events.loadedmetadata();
assert.equal(audio.currentTime,9);
assert.ok(buttons.every(b=>b.disabled));
assert.match(ids.status.textContent,/ending descriptions are below/);
console.log("Exact embedded MP3, six silent cue jumps, six timeline boundaries, delayed metadata and audio-error fallback verified.");
