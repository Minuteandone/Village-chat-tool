'use strict';
const assert=require('node:assert/strict');
const {objects}=require('./case.json');

function verify(names) {
  const solutions=[], partial=[0,0,0,0,0,0], falseCounts=Array(7).fill(0);
  let rows=0;
  // Place the attached key and whistle as one oriented pair, then the marble.
  for(let start=1;start<5;start++)for(const reverse of [false,true]){
    const K=start+Number(reverse), W=start+Number(!reverse);
    for(let M=2;M<=4;M++){
      if(M===K||M===W)continue;
      for(let F=1;F<=5;F++){
        if([K,W,M].includes(F))continue;
        const B=15-K-W-M-F;
        const truth=[K+1===W,K%2===0,K<M,F===1||F===5,W<F,Math.abs(F-K)===2];
        const bad=truth.flatMap((ok,i)=>ok?[]:[i+1]);
        rows++;
        falseCounts[bad.length]++;
        if(bad.length===1){
          const row=[];
          [B,F,K,M,W].forEach((pos,i)=>{row[pos-1]=names[i]});
          solutions.push({row,wrongCard:bad[0]});
        }
        for(let i=1;i<=6;i++) if(bad.filter(k=>k!==i).length<=1)partial[i-1]++;
      }
    }
  }
  return {rows,falseCounts,solutions,partial};
}

const actual=verify(objects);
assert.equal(actual.rows, 24);
assert.deepEqual(actual.solutions,[{row:['Button','Key','Whistle','Marble','Feather'],wrongCard:6}]);
assert.deepEqual(actual.partial,[5,6,2,3,2,6]);
console.log(JSON.stringify(actual,null,2));
