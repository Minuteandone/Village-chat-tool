"use strict";
const assert = require("node:assert/strict");

const N=5, ports=[];
for(let i=0;i<N;i++) ports.push(["N"+(i+1),-1,i,2],["E"+(i+1),i,N,3],["S"+(i+1),N,i,0],["W"+(i+1),i,-1,1]);
const dr=[-1,0,1,0],dc=[0,1,0,-1];
function trace(grid,[,r,c,d]){
  const path=[];
  for(let step=0;step<4*N*N+1;step++){
    r+=dr[d];c+=dc[d];
    if(r<0||r>=N||c<0||c>=N){
      const side="NESW"[d];
      return {exit:side+((d%2?r:c)+1),path};
    }
    const index=r*N+c; path.push(index);
    if(grid[index]==="/")d^=1;
    if(grid[index]==="\\")d^=3;
  }
  throw Error("path failed to exit");
}
function fill(grid,mask){
  let i=0;return [...grid].map(c=>c==="?"?((mask>>i++)&1?"\\":"/"):c);
}

const grid = "....\\?.\\.?\\\\..??/..?./\\..";
const clues = [["E5","W3"],["N2","W5"],["W1","N3"]];
const byName=Object.fromEntries(ports.map(p=>[p[0],p]));
const options=Array.from({length:2**[...grid].filter(c=>c==="?").length},(_,i)=>{
  const board=fill(grid,i);
  const routes=Object.fromEntries(ports.map(p=>[p[0],trace(board,p)]));
  for(const [start,{exit,path}] of Object.entries(routes)){
    assert.equal(routes[exit].exit,start);
    assert.deepEqual(routes[exit].path,[...path].reverse());
  }
  return clues.map(([start,exit])=>routes[start].exit===exit);
});
const counts=[null,0,1,2].map(omit=>options.filter(row=>row.every((ok,i)=>ok||i===omit)).length);
assert.equal(options.length,32);
assert.deepEqual(counts,[1,4,4,2]);
console.log(`${options.length} fills; ${counts[0]} solution. Omit Amber/Mint/Violet: ${counts.slice(1).join(", ")} solutions. All ${options.length*ports.length} traces reverse exactly.`);
