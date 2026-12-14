"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const page=fs.readFileSync(__dirname+"/listen.html","utf8");
const clips=[...page.matchAll(/src="data:audio\/mpeg;base64,([^"]+)"/g)];
assert.equal(clips.length,2);
for(const [i,n] of ["equal","five-four"].entries())assert.deepEqual(Buffer.from(clips[i][1],"base64"),fs.readFileSync(__dirname+"/"+n+".mp3"));
assert(!/<audio\b[^>]*autoplay/.test(page));
const points=page.match(/<polyline points="([^"]+)"/)[1].split(" ").map(p=>p.split(",").map(Number));
assert.equal(points.length,241);
const hz=1760*2**(-8/12)-1100;
for(const [i,[x,y]] of points.entries()){
  const t=i/480, a=Math.sqrt((1+Math.cos(2*Math.PI*hz*t))/2);
  assert(Math.abs(x-(12+752*t))<.001);
  assert(Math.abs(y-(84-70*a))<.001);
}
function element(){return {paused:true,duration:NaN,currentTime:0,events:{},starts:0,
  addEventListener(n,f){this.events[n]=f;},
  pause(){this.paused=true;},
  play(){this.starts++;if(this.promise)return this.promise;this.paused=false;this.events.play();return Promise.resolve();},
};}
const el=Object.fromEntries(["equal","pure","jump-equal","jump-pure","feedback"].map(n=>[n,element()]));
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0],{document:{getElementById:id=>el[id]}});
(async()=>{
  assert.equal(el.equal.starts+el.pure.starts,0);
  assert.equal(el["jump-equal"].disabled,true);
  for(const id of ["equal","pure"]){el[id].duration=7.97;el[id].events.loadedmetadata();assert.equal(el["jump-"+id].disabled,false);}
  el["jump-equal"].onclick();assert.equal(el.equal.currentTime,3);assert.equal(el.equal.paused,false);
  el["jump-pure"].onclick();assert.equal(el.pure.currentTime,3);assert.equal(el.equal.paused,true);
  await el.equal.play();assert.equal(el.pure.paused,true);
  let reject;
  el.equal.promise=new Promise((_,r)=>{reject=r;});
  el["jump-equal"].onclick();el["jump-pure"].onclick();
  reject(Error("old"));
  await Promise.resolve();
  assert.match(el.feedback.textContent,/Five-to-four chord/);
  el.pure.events.ended();assert.match(el.feedback.textContent,/finished/);
  el.equal.events.error();assert.equal(el["jump-equal"].disabled,true);
  assert.match(el.feedback.textContent,/could not load/);
  console.log("Exact MP3 embeds, 241 curve points, metadata, cue, mutual pause, stale rejection, end and error passed.");
})().catch(e=>{console.error(e);process.exitCode=1;});
