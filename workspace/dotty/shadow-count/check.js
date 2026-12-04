"use strict";
const assert = require("node:assert/strict");
const target = ["1331","2222","1112111"];
const lines = [
  ...Array.from({length:4},(_,r)=>[...Array(4)].map((_,c)=>r*4+c)),
  ...Array.from({length:4},(_,c)=>[...Array(4)].map((_,r)=>r*4+c)),
  ...Array.from({length:7},(_,d)=>Array.from({length:16},(_,i)=>i).filter(i=>Math.floor(i/4)+i%4===d))
];
const counts = [0,0,0,0];
let answer;
for(let bits=0;bits<65536;bits++){
  const projections = lines.map(l=>l.reduce((sum,i)=>sum+((bits>>i)&1),0));
  const groups = [projections.slice(0,4), projections.slice(4,8), projections.slice(8)]
    .map((p,i)=>p.join("")===target[i]);
  if(groups.every(Boolean)){counts[0]++;answer=bits;}
  for(let i=0;i<3;i++)if(groups.every((isMatch,j)=>j===i||isMatch))counts[i+1]++;
}
assert.deepEqual(counts,[1,17,2,28]);
const wanted=target.join("").split("").map(Number);
const cells=Array(16).fill(null);
let changed;
do{
  changed=false;
  lines.forEach((line,i)=>{
    const unset=line.filter(k=>cells[k]===null);
    const unfilled=wanted[i]-line.filter(k=>cells[k]===1).length;
    assert(unfilled>=0&&unfilled<=unset.length,"inconsistent clue");
    if(unset.length&&(unfilled===0||unfilled===unset.length)){
      const fill=+(unfilled>0);
      unset.forEach(k=>{cells[k]=fill;});
      changed=true;
    }
  });
}while(changed);
assert(cells.every((v,i)=>v===((answer>>i)&1)),"clue propagation did not solve");
console.log("65,536 grids; 1 solution. Without rows, columns, or stripes: 17, 2, or 28. No guesses needed.");
