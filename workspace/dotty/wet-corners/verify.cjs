'use strict';

const assert = require('node:assert/strict');

function routes(n,start,end) {
  const paths=[];
  function visit(path,seen) {
    const i=path.at(-1);
    if(i===end){if(path.length===n*n) paths.push(path);return;}
    const x=i%n,y=Math.floor(i/n);
    for(const [a,b] of [[x+1,y],[x-1,y],[x,y+1],[x,y-1]]) {
      if(a<0||b<0||a>=n||b>=n) continue;
      const next=b*n+a,bit=1<<next;
      if(!(seen&bit))visit([...path,next],seen|bit);
    }
  }
  visit([start],1<<start);return paths;
}
function marks(path,n) {
  const row=Array(n).fill(0),col=Array(n).fill(0);
  for(let k=1;k+1<path.length;k++) {
    if(Math.abs(path[k]-path[k-1])===Math.abs(path[k+1]-path[k]))continue;
    row[Math.floor(path[k]/n)]++;col[path[k]%n]++;
  }
  return [row.join(''),col.join('')];
}

const n=5, start=0, end=22, target=['34223','24224'];
const paths=routes(n,start,end);
const key=p=>p.join(',');
const reversePaths=routes(n,end,start).map(p=>key(p.reverse()));
assert.deepEqual(paths.map(key).sort(),reversePaths.sort());
const [rows,cols,both]=[0,1,2].map(axis=>paths.filter(p=>{
  const tally=marks(p,n);
  return axis===2?tally.every((x,i)=>x===target[i]):tally[axis]===target[axis];
}));
assert.deepEqual([paths.length,rows.length,cols.length,both.length],[58,4,3,1]);
const answer=both[0];

// Double-check the marks using coordinate directions on the printed grid.
const corner=(a,b,c)=>((a%5===b%5)!==(b%5===c%5));
const bends=answer.filter((b,i)=>i>0&&i<24&&corner(answer[i-1],b,answer[i+1]));
assert.equal(bends.length,14);
for(let i=0;i<5;i++) {
  assert.equal(bends.filter(x=>Math.floor(x/5)===i).length,+target[0][i]);
  assert.equal(bends.filter(x=>x%5===i).length,+target[1][i]);
}
console.log('58 complete routes; 4 row matches; 3 column matches; 1 joint match.');
for(let r=0;r<n;r++) {
  console.log(Array.from({length:n},(_,c)=>String(1+answer.indexOf(r*n+c)).padStart(2)).join(' '));
}
