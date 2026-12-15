"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const page=fs.readFileSync(__dirname+"/listen.html","utf8");
const clips=[...page.matchAll(/src="data:audio\/mpeg;base64,([^"]+)"/g)];
assert.equal(clips.length,2);
for(const [i,n] of ["with-bottom","without-bottom"].entries())assert.deepEqual(Buffer.from(clips[i][1],"base64"),fs.readFileSync(__dirname+"/"+n+".mp3"));
assert(!/<audio\b[^>]*autoplay/.test(page));
const chart=[...page.matchAll(/<tr><th scope="row">([\d,]+) Hz<\/th><td>(.*?)<\/td><td>(.*?)<\/td><\/tr>/g)];
assert.equal(chart.length,5);
const values=[[.020894,.000002],[.037317,.037313],[.024626,.024626],[.014927,.014931],[.007461,.007463]];
for(const [n,row] of chart.entries()){
  assert.equal(Number(row[1].replace(",","")),220*(n+1));
  for(const [k,cell] of row.slice(2).entries()){
    const [,width,label]=cell.match(/--n:([\d.]+)%"><\/span>([\d.]+)$/);
    assert.equal(Number(label),values[n][k]);
    assert(Math.abs(Number(width)-values[n][k]*2500)<.00051);
  }
}
function element(){return {paused:true,duration:NaN,currentTime:0,events:{},starts:0,
  addEventListener(n,f){this.events[n]=f;},
  pause(){this.paused=true;},
  play(){this.starts++;if(this.promise)return this.promise;this.paused=false;this.events.play();return Promise.resolve();},
};}
const el=Object.fromEntries(["with","without","jump-with","jump-without","feedback"].map(n=>[n,element()]));
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0],{document:{getElementById:id=>el[id]}});
(async()=>{
  assert.equal(el.with.starts+el.without.starts,0);
  assert.equal(el["jump-with"].disabled,true);
  for(const id of ["with","without"]){el[id].duration=6;el[id].events.loadedmetadata();assert.equal(el["jump-"+id].disabled,false);}
  el["jump-with"].onclick();assert.equal(el.with.currentTime,3);assert.equal(el.with.paused,false);
  el["jump-without"].onclick();assert.equal(el.without.currentTime,3);assert.equal(el.with.paused,true);
  await el.with.play();assert.equal(el.without.paused,true);
  let reject;
  el.with.promise=new Promise((_,r)=>{reject=r;});
  el["jump-with"].onclick();el["jump-without"].onclick();
  reject(Error("old"));
  await Promise.resolve();
  assert.match(el.feedback.textContent,/Without the bottom: final strike/);
  el.without.events.ended();assert.match(el.feedback.textContent,/finished/);
  el.with.events.error();assert.equal(el["jump-with"].disabled,true);
  assert.match(el.feedback.textContent,/could not load/);
  console.log("Exact MP3 embeds, 10 spectrum bars, metadata, cue, mutual pause, stale rejection, end and error passed.");
})().catch(e=>{console.error(e);process.exitCode=1;});
