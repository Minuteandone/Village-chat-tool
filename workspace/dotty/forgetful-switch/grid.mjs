// Reachability over a union of small grid cells, instead of merging into a box.
// Padded floating-point bounds, not formal interval arithmetic.
import {H,B,X,O,OB,words,train,step,logit} from "./train.mjs";

import assert from "node:assert/strict";
import {pathToFileURL} from "node:url";

const PAD = 1e-9;
const training = [1,2,3,4].flatMap(words);
function bounds(p, lo, hi, offset, bias) {
  let low = bias, high = bias;
  for (let j=0; j<H; j++) {
    const a = p[offset+j]*lo[j], b = p[offset+j]*hi[j];
    low += Math.min(a,b);
    high += Math.max(a,b);
  }
  return [low-PAD, high+PAD];
}
function cover(p, N, limit=250000) {
  assert(Number.isInteger(N) && N >= 2 && N <= 1024);
  const todo = [], seen = new Set();
  let minSignedLogit = Infinity, cellEdges = 0, cellOutputs = 0;
  function add(parity, indices) {
    const key = indices.reduce((code,i)=>code*N+i,parity);
    if (seen.has(key)) return;
    seen.add(key);
    todo.push([parity,indices]);
  }
  const index = x=>Math.max(0,Math.min(N-1,Math.floor((x+1)*N/2)));
  function reach(parity, lo, hi) {
    for (const bit of [0,1]) {
      const a=[], b=[];
      for (let i=0;i<H;i++) {
        const [l,u]=bounds(p,lo,hi,i*H,p[B+i]+p[X+i]*(2*bit-1));
        a.push(index(Math.tanh(l)-PAD)); b.push(index(Math.tanh(u)+PAD));
      }
      for(let i=a[0];i<=b[0];i++)for(let j=a[1];j<=b[1];j++)
      for(let k=a[2];k<=b[2];k++)for(let l=a[3];l<=b[3];l++){
        add(parity^bit,[i,j,k,l]);
        cellOutputs++;
      }
      cellEdges++;
    }
  }
  const zero=Array(H).fill(0);
  reach(0,zero,zero);
  for (let k=0;k<todo.length;k++) {
    if(todo.length>limit) return {N,cells:todo.length,status:"cell limit"};
    const [parity,indices]=todo[k];
    const lo=indices.map(i=>2*i/N-1), hi=indices.map(i=>2*(i+1)/N-1);
    const [l,u]=bounds(p,lo,hi,O,p[OB]);
    minSignedLogit=Math.min(minSignedLogit,parity?l:-u);
    if (minSignedLogit<=0) return {N,cells:todo.length,status:"ambiguous cell",minSignedLogit};
    reach(parity,lo,hi);
  }
  return {N,cells:todo.length,cellEdges,cellOutputs,minSignedLogit,status:"closed",cover:todo};
}

// Independent check: same dynamics, but center/radius arithmetic and
// Cartesian products of integer coordinate ranges, not the builder's loops.
function verify(p, N, cells) {
  const key = (y,idx)=>[y,...idx].join(",");
  const map = new Set(cells.map(([y,idx])=>key(y,idx)));
  assert.equal(map.size,cells.length);
  const rows = Array.from({length:H},(_,i)=>p.slice(i*H,(i+1)*H));
  const dot = (a,b)=>a.reduce((n,v,i)=>n+v*b[i],0);
  const abs = a=>a.map(Math.abs);
  const z=p.slice(O,OB), unit=1/N;
  let edges = 0, minSignedLogit=Infinity;
  function transitions(y, center, radii) {
    for (const bit of [0,1]) {
      const ranges=rows.map((row,i)=>{
        const c=dot(row,center)+p[B+i]+p[X+i]*(2*bit-1);
        const r=dot(abs(row),radii)+PAD;
        const l=Math.tanh(c-r)-PAD, u=Math.tanh(c+r)+PAD;
        return [Math.max(0,Math.floor((l+1)*N/2)),Math.min(N-1,Math.floor((u+1)*N/2))];
      });
      let coordinates=[[]];
      for (const [first,last] of ranges) {
        coordinates=coordinates.flatMap(idx=>Array.from({length:last-first+1},(_,i)=>[...idx,first+i]));
      }
      for (const idx of coordinates) assert(map.has(key(y^bit,idx)),"Missing destination");
      edges++;
    }
  }
  transitions(0,Array(H).fill(0),Array(H).fill(0));
  for(const [y,idx] of cells) {
    assert(y===0||y===1);
    assert(idx.length===H && idx.every(i=>Number.isInteger(i)&&i>=0&&i<N));
    const c=idx.map(i=>(2*i+1)/N-1), r=idx.map(()=>unit);
    const margin=(2*y-1)*(dot(z,c)+p[OB])-dot(abs(z),r)-PAD;
    assert(margin>0,"Ambiguous output");
    minSignedLogit=Math.min(minSignedLogit,margin);
    transitions(y,c,r);
  }
  return {edges,minSignedLogit};
}
function finiteCheck(p,N,cells) {
  const map = new Set(cells.map(([y,idx])=>[y,...idx].join(",")));
  let total=0;
  for(let n=1;n<=12;n++)for(const [bits,y] of words(n)){
    const h=bits.reduce((a,b)=>step(p,a,b),Array(H).fill(0));
    const idx=h.map(v=>Math.min(N-1,Math.floor((v+1)*N/2)));
    assert.equal(Number(logit(p,h)>=0),y);
    assert(map.has([y,...idx].join(",")));
    total++;
  }
  return total;
}
export {cover, verify};

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const p=train(7,training);
  const rows=[16,32,64,128,256].map(n=>cover(p,n));
  const tight=rows.find(r=>r.N===64);
  assert.equal(tight.status,"closed");
  const verified=verify(p,64,tight.cover);
  assert.equal(verified.edges,tight.cellEdges);
  assert(Math.abs(verified.minSignedLogit-tight.minSignedLogit)<1e-10);
  assert.throws(()=>verify(p,64,tight.cover.slice(1)),/Missing destination/);
  const finiteStates=finiteCheck(p,64,tight.cover);
  const clean=rows.map(({cover,...stats})=>stats);
  const report={seed:7, coordinateRange:[-1,1], numericalPadding:PAD,
    grids:clean,independentCheck:verified, finiteStates, removedCellTest:"rejected"};
  console.log(JSON.stringify(report,null,2));
}
