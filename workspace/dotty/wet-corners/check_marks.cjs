'use strict';
const assert=require('node:assert/strict');

function redraw(size, start, finish, corners){
  const row=i=>Math.floor(i/size), col=i=>i%size, edges=[];
  const mark=new Set(corners);
  const rowOdd=r=>corners.reduce((b,i)=>b^(row(i)===r),0);
  const colOdd=c=>corners.reduce((b,i)=>b^(col(i)===c),0);
  // If endpoints share a row, they lie in distinct columns.
  const horizontal=i=>row(start)!==row(finish)?rowOdd(row(i)):1^colOdd(col(i));
  const endpoints=[start,finish];
  for(const axis of [0,1]){
    const stride=axis===0?1:size;
    for(let a=0;a<size;a++){
      let ink=0;
      for(let b=0;b<size;b++){
        const i=axis===0?a*size+b:b*size+a;
        const flip=mark.has(i)?1:endpoints.includes(i)?horizontal(i)^axis:0;
        ink^=flip;
        if(b===size-1) assert.equal(ink,0);
        else if(ink)edges.push([i,i+stride]);
      }
    }
  }
  return edges.map(([a,b])=>a+':'+b).sort();
}

function verify(size){
  let count=0;
  function walk(path, seen){
    const end=path.at(-1), start=path[0];
    if(path.length>1){
      const corners=[], used=[];
      for(let k=1;k<path.length;k++){
        const a=path[k-1],b=path[k];
        used.push(Math.min(a,b)+':'+Math.max(a,b));
        if(k>=2&&Math.abs(a-path[k-2])!==Math.abs(b-a))corners.push(a);
      }
      assert.deepEqual(redraw(size,start,end,corners),used.sort());
      count++;
    }
    for(let j=0;j<size*size;j++){
      if(seen.has(j)||Math.abs(end%size-j%size)+Math.abs((end/size|0)-(j/size|0))!==1)continue;
      seen.add(j);path.push(j);walk(path,seen);path.pop();seen.delete(j);
    }
  }
  for(let i=0;i<size*size;i++)walk([i],new Set([i]));
  return count;
}
const count=verify(4);
assert.equal(count,28496);
console.log('Reconstructed all '+count+' oriented nontrivial simple routes on a 4×4 grid.');
