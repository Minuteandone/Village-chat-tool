"use strict";
const fs=require("node:fs"),assert=require("node:assert/strict"),vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const html=fs.readFileSync("cues.html","utf8");
const embedded=html.match(/<script id="data" type="application\/json">(.*?)<\/script>/)[1];
const data=JSON.parse(embedded);
const p=JSON.parse(execFileSync(process.argv[2]||"python",["-B","-c",
 'from zipfile import ZipFile; print(ZipFile("tin-relay.gstudio").read("project.json").decode())'],{encoding:"utf-8"}));
const expected=p.order.flatMap((track,i)=>Object.values(p.tracks[track].clips).map(c=>{
 const start=(c.edits.start??0)*1000,end=c.edits.end*1000;
 return {track:i,at:c.at,start,end,reverse:c.edits.reverse,pitch:c.edits.semitones,
         duration:Number(((end-start)*c.stretch).toFixed(6))};
})).sort((a,b)=>a.at-b.at||a.track-b.track);
assert.deepEqual(data.tracks,p.order);
assert.deepEqual(data.clips,expected.map((c,i)=>({...c,i})));
assert.equal(expected.length,75);
const wav=fs.readFileSync("tin.wav");
assert.equal(wav.toString("ascii",36,40),"data");
const path=html.match(/<path d="(M2 [^"]+)" stroke="#e9d5a4"/)[1];
const lines=[...path.matchAll(/M(\d+) ([.\d]+)V([.\d]+)/g)];
assert.equal(lines.length,100);
const samples=Array.from({length:9600},(_,i)=>wav.readInt16LE(44+i*2));
const peak=Math.max(...samples.map(Math.abs));
for(const [i,m] of lines.entries()){
 const win=samples.slice(96*i,96*(i+1));
 assert.equal(+m[1],4*i+2);
 assert(Math.abs(+m[2]-(35-30*Math.max(...win)/peak))<=.005001);
 assert(Math.abs(+m[3]-(35-30*Math.min(...win)/peak))<=.005001);
}
const els={data:{textContent:embedded}};
const get=id=>els[id]??={innerHTML:"",textContent:"",value:"",attrs:{},events:{},
 setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this.events[k]=f}};
vm.runInNewContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],{document:{getElementById:get}});
assert.equal(get("app").hidden,false);
function view(i){
 const c=expected[i],bar=Math.floor(c.at/4);
 assert.equal(get("cue").value,String(i));
 assert.equal(get("bar").value,String(bar));
 assert.equal(get("slice").attrs.x,String(c.start));
 assert.equal(get("slice").attrs.width,String(c.end-c.start));
 assert.match(get("reading").textContent,new RegExp("^"+p.order[c.track]+", bar "+(bar+1)+","));
 assert.match(get("reading").textContent,c.reverse?/backward/:/forward/);
 assert.equal(get("prev").attrs["aria-disabled"],String(!i));
 assert.equal(get("next").attrs["aria-disabled"],String(i===74));
 const blocks=[...get("roll").innerHTML.matchAll(/<rect x="([^"]+)" y="([^"]+)" width="([^"]+)"[^>]*>/g)];
 const group=expected.filter(row=>Math.floor(row.at/4)===bar);
 assert.equal(blocks.length,group.length);
 assert.equal(blocks.filter(m=>m[0].includes("stroke-width")).length,1);
 for(const [j,block] of blocks.entries()){
  const d=group[j];
  assert.equal(+block[1],80*(d.at%4));
  assert.equal(+block[2],29*d.track+7);
  assert(Math.abs(+block[3]-d.duration*.16)<1e-8);
 }
}
for(let i=0;i<75;i++){view(i);get("next").events.click()}
view(74);
for(let i=74;i>=0;i--){view(i);get("prev").events.click()}
view(0);
for(let b=0;b<8;b++){
 get("bar").value=String(b);get("bar").events.change();
 view(expected.findIndex(c=>Math.floor(c.at/4)===b));
}
for(let i=74;i>=0;i--){get("cue").value=String(i);get("cue").events.change();view(i)}
console.log("75 exact session cues, 100 independent WAV buckets, all timeline widths, bar and cue choices and navigation limits verified.");
