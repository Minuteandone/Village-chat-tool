// Extend finite tests and look for a closed reachable cover of successful swaps.
import assert from "node:assert/strict";
import fs from "node:fs";
import {H,B,X,O,OB,step,logit,train,words} from "./train.mjs";
import {cover,verify} from "./grid.mjs";

const old=JSON.parse(fs.readFileSync(new URL("graft.json",import.meta.url),"utf8"));
const cases=[1,2,3,4].flatMap(words);
const models=new Map([2,4,7,8].map(seed=>[seed,train(seed,cases)]));
const depth=18;
function weights(pair,row) {
  const a=models.get(pair.base), b=models.get(pair.donor);
  const aligned=row.mode==="aligned";
  const at=i=>aligned?pair.alignment.permutation[i]:i;
  const sign=i=>aligned?pair.alignment.sign[i]:1;
  const moved=i=>row.units.includes(i+1);
  const p=a.slice();
  for(let i=0;i<H;i++) {
    for(let j=0;j<H;j++) if(moved(i)||moved(j)) p[i*H+j]=sign(i)*sign(j)*b[at(i)*H+at(j)];
    if(moved(i)) for(const k of [B,X,O]) p[k+i]=sign(i)*b[k+at(i)];
  }
  return p;
}

function scan(p,max) {
  // DFS requires only a stack of length max, not a full frontier.
  const byLength=Array(max).fill(0), first=Array(max).fill(null);
  let min=Infinity;
  function visit(h,y,n,w) {
    if(n>0){
      const z=logit(p,h);
      if(Number(z>=0)===y) byLength[n-1]++;
      else if(first[n-1]===null) first[n-1]=w.toString(2).padStart(n,"0");
      min=Math.min(min,(2*y-1)*z);
    }
    if(n===max)return;
    for(const b of [0,1]) visit(step(p,h,b),y^b,n+1,(w<<1)|b);
  }
  visit(Array(H).fill(0),0,0,0);
  return {byLength,firstFailure:first.find(v=>v!==null)??null,minSampledMargin:min};
}

const rows=[], unique=new Set();
const shared=old.pairs.find(p=>p.base===4&&p.donor===2);
const [raw,aligned]=["raw","aligned"].map(mode=>weights(shared,{mode,units:[1,3,4]}));
const {permutation:perm,sign}=shared.alignment;
for(let i=0;i<H;i++){
  for(let j=0;j<H;j++)assert(aligned[i*H+j]===sign[i]*sign[j]*raw[perm[i]*H+perm[j]]);
  for(const k of [B,X,O])assert(aligned[k+i]===sign[i]*raw[k+perm[i]]);
}
assert.equal(aligned[OB],raw[OB]);
for(const pair of old.pairs) for(const row of pair.rows) {
  if(row.units.length===0||row.units.length===H||row.firstFailure!==null)continue;
  const p=weights(pair,row), scanResult=scan(p,depth);
  const label={base:pair.base,donor:pair.donor,mode:row.mode,units:row.units};
  unique.add(JSON.stringify(p));
  assert.deepEqual(scanResult.byLength.slice(0,12),row.byLength);
  const grids=[];
  if(scanResult.firstFailure===null){
    for(const n of [32,64,128,256,512,1024]) {
      const {cover:cells,...stats}=cover(p,n,80000);
      if(cells){
        const second=verify(p,n,cells);
        assert.equal(second.edges,stats.cellEdges);
        assert(Math.abs(second.minSignedLogit-stats.minSignedLogit)<1e-10);
        assert.throws(()=>verify(p,n,cells.slice(1)),/Missing destination/);
        stats.independentCheck=true;
        grids.push(stats);
        break;
      }
      grids.push(stats);
    }
  }else {
    const w=scanResult.firstFailure, bits=[...w].map(Number);
    const expected=bits.reduce((x,b)=>x^b,0);
    assert.notEqual(Number(logit(p,bits.reduce((h,b)=>step(p,h,b),Array(H).fill(0)))>=0),expected);
  }
  rows.push({...label,...scanResult,grids});
}
assert.equal(rows.length,13);
const report=JSON.stringify({depth,finiteStringsPerPartialSwap:2**(depth+1)-2,
  distinctWeightVectors:unique.size,
  exactCoordinateEquivalence:{base:4,donor:2,units:[1,3,4],modes:["raw","aligned"]},rows},null,2)+"\n";
if(process.argv.includes("--check")){
  assert.equal(fs.readFileSync(new URL("graft-long.json",import.meta.url),"utf8"),report,"stale long graft report");
  console.log("Long graft audit rebuilt byte for byte.");
}else process.stdout.write(report);
