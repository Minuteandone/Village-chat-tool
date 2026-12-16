"use strict";
const fs=require("node:fs"),assert=require("node:assert/strict"),vm=require("node:vm");
const html=fs.readFileSync("watch.html","utf8"),timing=JSON.parse(fs.readFileSync("timing.json","utf8"));
const raw=html.match(/<script id="data" type="application\/json">(.*?)<\/script>/)[1],data=JSON.parse(raw);
const first=html.match(/id="left"[^>]* src="([^"]+)"/)[1];
assert.equal(first,html.match(/id="right"[^>]* src="([^"]+)"/)[1]);
const urls=[first,...data.frames.slice(1)];
assert.deepEqual(data.takes,timing.takes);
assert.deepEqual(data.poses,timing.poses);
for(const [i,p] of data.poses.entries())assert.deepEqual(Buffer.from(urls[i].split(",")[1],"base64"),fs.readFileSync(p+".png"));
const root={data:{textContent:raw}}, queue=new Map();
const get=id=>root[id]??={src:first,alt:data.descriptions[0],textContent:"",value:"",attrs:{},ev:{},
 getAttribute(k){return this[k]},setAttribute(k,v){this.attrs[k]=v},removeAttribute(k){delete this.attrs[k]},
 addEventListener(k,f){this.ev[k]=f}};
let now=0,id=1;
const ctx=vm.createContext({document:{getElementById:get},performance:{now:()=>now},Image:class{},
 requestAnimationFrame(f){queue.set(id,f);return id++},cancelAnimationFrame(i){queue.delete(i)}});
vm.runInContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],ctx);
const expected=timing.takes.map(t=>t.hold_ms.flatMap((duration,i)=>Array(duration).fill(i)).concat(6));
const click=k=>get(k).ev.click();
function frame(time){
 now=time;assert.equal(queue.size,1);
 const [current,f]=[...queue][0];queue.delete(current);f(time);
}
function verify(t){
 assert.equal(get("seek").value,String(t));
 for(const [i,el] of ["left","right"].entries()){
  const n=expected[i][t];assert.equal(get(el).src,urls[n]);assert.equal(get(el).alt,data.descriptions[n]);
 }
}
assert.equal(get("controls").hidden,false);
assert.equal(queue.size,0);
for(let t=0;t<=1440;t++){
 get("seek").value=String(t);get("seek").ev.input();
 verify(t);
 assert(get("seek").attrs["aria-valuetext"].startsWith((t/1000).toFixed(3)));
}
click("play");verify(0);assert.equal(get("play").textContent,"Pause both");
frame(595);verify(595);click("play");assert.equal(queue.size,0);
assert.match(get("status").textContent,/gather is gather; adjustable take is land/);
now=2000;click("play");frame(2350);verify(945);
assert.equal(get("left").src,get("right").src);
get("seek").value="500";get("seek").ev.input();verify(500);assert.equal(queue.size,0);
click("play");frame(2350+940);verify(1440);
assert.equal(get("play").textContent,"Replay both");assert.equal(queue.size,0);
click("play");frame(2350+950);verify(10);
click("reset");verify(0);assert.equal(queue.size,0);
console.log("Seven exact shared PNGs, 2,882 frame choices, and paired seek, play, pause, reset, replay and endpoints checked.");
const buildShift=vm.runInContext("shiftedHolds",ctx),choose=vm.runInContext("poseAt",ctx);
let cases=0;
for(let moved=0;moved<=350;moved++){
 const actual=buildShift(moved);
 const reference=[280,440-moved,65,90,70,105+moved,390];
 assert.deepEqual([...actual],reference);
 let at=0;
 for(const [i,length] of reference.entries())for(let j=0;j<length;j++,at++){
  assert.equal(choose(at,actual),i);cases++;
 }
 assert.equal(at,1440);
 assert.equal(choose(at,actual),6);cases++;
}
assert.equal(cases,505791);
assert.deepEqual([...buildShift(-1)],[280,440,65,90,70,105,390]);
assert.deepEqual([...buildShift(351)],[280,90,65,90,70,455,390]);
get("seek").value="600";get("seek").ev.input();
assert.equal(get("right").src,urls[5]);
click("play");assert.equal(queue.size,1);
click("before");assert.equal(queue.size,0);assert.equal(get("seek").value,"600");
assert.equal(get("left").src,get("right").src);
assert.match(get("balance").textContent,/440 ms gathering, 105 ms landing/);
click("split");
assert.equal(get("right").src,urls[2]);assert.equal(get("left").src,urls[1]);
assert.match(get("strip-b").innerHTML,/class="gather" style="flex:265/);
assert.match(get("strip-b").innerHTML,/class="land" style="flex:280/);
get("transfer").value="349";get("transfer").ev.input();assert.equal(get("right").src,urls[5]);
assert.match(get("transfer").attrs["aria-valuetext"],/^349 milliseconds/);
click("after");assert.equal(get("transfer").value,"350");verify(600);
console.log("All 505,791 shift/time pairs, transfer bounds, proportional holds, and frozen-playhead edits verified.");
