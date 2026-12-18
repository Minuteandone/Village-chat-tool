'use strict';

(function check(){
const n=12, full=(1<<n)-1, mod=x=>(x+n)%n, slots=Array.from({length:n},(_,i)=>i);
const invariant=(p)=>Math.min(...[1,-1].flatMap(sign=>slots.map(shift=>p.reduce((m,i)=>m|(1<<mod(i*sign+shift)),0))));
const pop=m=>{let c=0;while(m){c++;m&=m-1;}return c;};
const groups=new Map(), seen=new Set();
let scanned=0;
for(let mask=0;mask<=full;mask++){
 if(pop(mask)!==4)continue;
 scanned++;
 const p=slots.filter(i=>mask&(1<<i));
 const pairs=Array(n).fill(0);
 for(const a of p)for(const b of p)pairs[mod(b-a)]++;
 const overlap=slots.map(k=>pop(mask&(((mask<<k)|(mask>>>(n-k)))&full)));
 if(String(pairs)!==String(overlap))throw Error('Lag profile mismatch: '+p);
 const key=invariant(p);
 if(seen.has(key))continue;
 seen.add(key);
 const bin=groups.get(String(pairs))||[];
 bin.push(p);groups.set(String(pairs),bin);
}
const collisions=[...groups].filter(([,p])=>p.length>1);
const clue=[0,1,3];
const hits=(p)=>[1,-1].some(sign=>slots.some(s=>clue.every(c=>p.includes(mod(sign*c+s)))));
const result={scanned,classes:seen.size,profiles:groups.size,collisions,clue,accepts:collisions[0][1].map(hits)};
if(scanned!==495||seen.size!==29||groups.size!==28||JSON.stringify(collisions)!=='[["4,1,1,1,1,1,2,1,1,1,1,1",[[0,1,4,6],[0,1,3,7]]]]'||String(result.accepts)!=='false,true')throw Error(JSON.stringify(result));
console.log(JSON.stringify(result,null,2));
})();
