// Check the output on each continuous successor box before snapping it to the grid.
import assert from "node:assert/strict";
import fs from "node:fs";
import {H,B,X,O,OB,words,train,step,logit} from "./train.mjs";

const prior=JSON.parse(fs.readFileSync(new URL("graft.json",import.meta.url),"utf8"));
const {alignment:{permutation,sign}}=prior.pairs.find(x=>x.base===2&&x.donor===4);
const training=[1,2,3,4].flatMap(words), p=train(2,training), d=train(4,training);
const swapped=i=>i===1||i===2;
const range=[0,1,2,3], zero=range.map(()=>0), pad=1e-9;
for(const i of range){
  for(const j of range)if(swapped(i)||swapped(j))p[i*H+j]=sign[i]*sign[j]*d[permutation[i]*H+permutation[j]];
  if(swapped(i))for(const k of [B,X,O])p[k+i]=sign[i]*d[k+permutation[i]];
}
function linear(lo,hi,k,b) {
  let l=b,u=b;
  for(const i of range){
    const a=p[k+i]*lo[i], c=p[k+i]*hi[i];
    l+=Math.min(a,c);u+=Math.max(a,c);
  }
  return [l-pad,u+pad];
}
function next(lo,hi,b){
  const l=[],u=[];
  for(const i of range){
    const [a,c]=linear(lo,hi,i*H,p[B+i]+p[X+i]*(2*b-1));
    l.push(Math.max(-1,Math.tanh(a)-pad));u.push(Math.min(1,Math.tanh(c)+pad));
  }
  return [l,u];
}
function enc(y,idx,N){return idx.reduce((n,i)=>n*N+i,y);}
function successorCover(N) {
  const grid=x=>Math.max(0,Math.min(N-1,Math.floor((x+1)*N/2)));
  const queued=[], seen=new Set();
  let min=Infinity, checks=0;
  function visit(y,lo,hi){
    for(const bit of [0,1]){
      const z=y^bit, [l,u]=next(lo,hi,bit);
      const [a,c]=linear(l,u,O,p[OB]);
      min=Math.min(min,z?a:-c);
      checks++;
      if(min<=0)return false;
      {
        const f=l.map(grid), t=u.map(grid);
        for(let i=f[0];i<=t[0];i++)for(let j=f[1];j<=t[1];j++)
        for(let k=f[2];k<=t[2];k++)for(let m=f[3];m<=t[3];m++){
          const idx=[i,j,k,m], id=enc(z,idx,N);
          if(!seen.has(id)){seen.add(id);queued.push([z,idx]);}
        }
      }
    }
    return true;
  }
  let ok=visit(0,zero,zero);
  for(let i=0;ok&&i<queued.length&&queued.length<=800000;i++){
    const [y,c]=queued[i];
    ok=visit(y,c.map(x=>2*x/N-1),c.map(x=>2*(x+1)/N-1));
  }
  return {N,checks,cells:queued.length,min,status:!ok?"ambiguous":queued.length>800000?"limit":"closed",queued};
}

// Independent center/radius pass over the supplied cell set, including
// both transitions from the unrounded initial state.
function verify(N,cells) {
  const key=(y,idx)=>[y,...idx].join(",");
  const lookup=new Set(cells.map(([y,idx])=>key(y,idx)));
  assert.equal(lookup.size,cells.length);
  const dot=(a,b)=>a.reduce((t,v,j)=>t+v*b[j],0);
  const radius=(w,r)=>dot(w.map(Math.abs),r);
  const rows=range.map(i=>p.slice(i*H,(i+1)*H)), out=p.slice(O,OB);
  let edges=0,min=Infinity;
  function visit(y,center,radii){
    for(const bit of [0,1]){
      const z=y^bit;
      const ranges=rows.map((row,i)=>{
        const c=dot(row,center)+p[B+i]+p[X+i]*(2*bit-1), r=radius(row,radii)+pad;
        return [Math.max(-1,Math.tanh(c-r)-pad),Math.min(1,Math.tanh(c+r)+pad)];
      });
      const mid=ranges.map(([l,u])=>(l+u)/2), rad=ranges.map(([l,u])=>(u-l)/2);
      const margin=(2*z-1)*(dot(out,mid)+p[OB])-radius(out,rad)-pad;
      assert(margin>0,"Ambiguous successor");
      min=Math.min(min,margin);
      const spans=ranges.map(([l,u])=>[l,u].map(x=>Math.max(0,Math.min(N-1,Math.floor((x+1)*N/2)))));
      function requireAll(prefix,i) {
        if(i===H){assert(lookup.has(key(z,prefix)),"Missing destination");return;}
        const [first,last]=spans[i];
        for(let j=first;j<=last;j++)requireAll([...prefix,j],i+1);
      }
      requireAll([],0);edges++;
    }
  }
  visit(0,zero,zero);
  const radii=range.map(()=>1/N);
  for(const [y,c] of cells)visit(y,c.map(i=>(2*i+1)/N-1),radii);
  return {edges,min};
}

assert(Number.isSafeInteger(enc(1,range.map(()=>8191),8192)));
const runs=[1024,2048,4096,8192].map(N=>successorCover(N));
const success=runs.at(-1);
assert.equal(success.status,"closed");
const crossCheck=verify(success.N,success.queued);
assert.equal(crossCheck.edges,success.checks);
assert(Math.abs(crossCheck.min-success.min)<1e-10);
assert.throws(()=>verify(success.N,success.queued.slice(1)),/Missing destination/);
const N=success.N, reached=new Set(success.queued.map(([y,c])=>enc(y,c,N)));
let finiteStates=0;
for(let n=1;n<=12;n++)for(const [bits,y] of words(n)){
  const h=bits.reduce((k,b)=>step(p,k,b),zero);
  assert.equal(Number(logit(p,h)>=0),y);
  assert(reached.has(enc(y,h.map(v=>Math.min(N-1,Math.floor((v+1)*N/2))),N)));
  finiteStates++;
}
const report=JSON.stringify({base:2,donor:4,units:[2,3],pad,
  runs:runs.map(({queued,...rest})=>rest),crossCheck,finiteStates,missingCell:"rejected"},null,2)+"\n";
if(process.argv.includes("--check")) {
  assert.equal(fs.readFileSync(new URL("graft-fine.json",import.meta.url),"utf8"),report);
  console.log("Fine graft audit rebuilt byte for byte.");
}else process.stdout.write(report);
