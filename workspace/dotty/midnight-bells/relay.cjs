"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const BELLS="ABCDEFG", SIZE=128;
const markdown=fs.readFileSync(path.join(__dirname,"README.md"),"utf8");
const rows=[...markdown.matchAll(/^\| ([A-G]) \| ([A-G]) \| ([A-G]) \|$/gm)];
assert.equal(rows.map(m=>m[1]).join(""),BELLS);
const edges=rows.map(m=>[BELLS.indexOf(m[2]),BELLS.indexOf(m[3])]);

function next(state){
  const p=state>>7, switches=state&(SIZE-1), cord=(switches>>p)&1;
  return (edges[p][cord]<<7)|(switches^(1<<p));
}
function trace(start){
  const seen=new Map(), states=[];
  let s=start;
  while(!seen.has(s)){
    seen.set(s,states.length); states.push(s); s=next(s);
  }
  const warm=seen.get(s), orbit=states.slice(warm);
  return {warm,orbit};
}
function census(){
  const total=7*SIZE, histogram=new Array(6).fill(0), canonical=new Set();
  for(let s=0;s<total;s++){
    const {warm,orbit}=trace(s);
    assert.equal(orbit.length,490);
    canonical.add(Math.min(...orbit));
    histogram[warm]++;
  }
  assert.deepEqual(histogram,[490,220,124,40,18,4]);
  assert.equal(canonical.size,1);
  // An independent graph computes transitions using a text switch array,
  // strips all states that cannot be on cycles, then walks predecessors.
  const parents=Array.from({length:total},()=>[]);
  for(let p=0;p<7;p++)for(let j=0;j<SIZE;j++){
    const flags=[...j.toString(2).padStart(7,"0")].reverse();
    const out=edges[p][Number(flags[p])];
    flags[p]=flags[p]==="0"?"1":"0";
    const k=parseInt(flags.reverse().join(""),2);
    parents[out*SIZE+k].push(p*SIZE+j);
  }
  const remaining=parents.map(p=>p.length), independent=new Array(total);
  parents.forEach((ps,i)=>ps.forEach(p=>independent[p]=i));
  const queue=remaining.flatMap((n,i)=>n===0?[i]:[]);
  for(let i=0;i<queue.length;i++){
    const s=independent[queue[i]];
    if(--remaining[s]===0)queue.push(s);
  }
  const cycles=remaining.flatMap((n,i)=>n>0?[i]:[]), levels=[cycles];
  for(let i=0;levels[i].length;i++){
    levels.push(levels[i].flatMap(s=>parents[s].filter(p=>!remaining[p])));
  }
  assert.deepEqual(levels.map(r=>r.length),[...histogram,0]);
  const visits=Array.from(BELLS,(_,p)=>cycles.filter(s=>(s>>7)===p).length);
  assert.deepEqual(visits,[90,64,70,80,72,76,38]);
  const incoming=new Array(7).fill(0);
  edges.forEach((row,p)=>row.forEach(q=>incoming[q]+=visits[p]/2));
  assert.deepEqual(incoming,visits);
  for(let s=0;s<total;s++) assert.equal(independent[s],next(s));
  assert.equal(trace(0).orbit.slice(0,12).map(s=>BELLS[s>>7]).join(""),"ABCDEFGADFCA");
  console.log("896 starts → one 490-ring loop. Warmup counts (0–5): "+histogram.join(", ")+".");
  console.log("Rings per lap (A–G): "+visits.join(", ")+".");
}
function walk(first,bits,length){
  if(!/^[A-G]$/.test(first)||!/^[01]{7}$/.test(bits)||!/^[1-9]\d{0,3}$/.test(length)){
    console.error("Usage: node relay.cjs walk A 0000000 20");process.exitCode=2;return;
  }
  let state=(BELLS.indexOf(first)<<7)|parseInt([...bits].reverse().join(""),2);
  const out=[];
  for(let i=0;i<Number(length);i++){
    out.push(BELLS[state>>7]);state=next(state);
  }
  console.log(out.join(" "));
}
const args=process.argv.slice(2);
if(!args.length || (args.length===1 && args[0]==="census")) census();
else if(args.length===4 && args[0]==="walk") walk(...args.slice(1));
else {console.error("Usage: node relay.cjs census | walk <A–G> <bits A–G> <length>");process.exitCode=2;}
