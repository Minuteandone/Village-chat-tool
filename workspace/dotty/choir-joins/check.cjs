'use strict';
const assert=require('node:assert/strict');
const all=15, single=[1,2,4,8];
const parts=m=>single.filter(x=>m&x).length;
const population=Array.from({length:14},(_,i)=>i+1);
const pairs=[];
for(const a of population)for(const b of population)if(a<b&&(a|b)===all)pairs.push([a,b]);
assert.equal(pairs.length,25);
assert.equal(pairs.filter(([a,b])=>!(a&b)).length,7);
const finalTypes={};
for(const [a,b] of pairs){
 const type=[parts(a),parts(b)].sort().join('+');
 finalTypes[type]=(finalTypes[type]||0)+1;
}
assert.deepEqual(finalTypes,{'1+3':4,'2+2':3,'2+3':12,'3+3':6});

// Search the player's choices chronologically, starting with the four singles.
// Every counted action produces a new voice; producing a duplicate cannot shorten a route.
const found=[0,0,0,0], trees=new Map();
function walk(book,steps) {
 if(book.has(all)){
    found[steps]++;
    if(steps===3)trees.set(book.get(all),(trees.get(book.get(all))||0)+1);
    return;
 }
 if(steps===3)return;
 const keys=[...book.keys()];
 for(const a of keys)for(const b of keys)if(a<b&&!book.has(a|b)){
    const next=new Map(book);
    next.set(a|b,'('+[book.get(a),book.get(b)].sort().join('+')+')');
    walk(next,steps+1);
 }
}
walk(new Map(single.map((m,i)=>[m,'ETBC'[i]])),0);
assert.deepEqual(found,[0,0,0,18]);
assert.equal(trees.size,15);
assert.equal([...trees.values()].filter(t=>t===2).length,3);
assert.equal([...trees.values()].filter(t=>t===1).length,12);

// Independent count: build every binary tree top down with disjoint leaves.
function forms(mask) {
 if(single.includes(mask))return ['ETBC'[single.indexOf(mask)]];
 const options=[];
 for(let a=1;a<mask;a++){
   if((a&mask)!==a)continue;
   const b=mask^a;
   if(a>=b)continue;
   for(const x of forms(a))for(const y of forms(b))options.push('('+[x,y].sort().join('+')+')');
 }
 return options;
}
assert.deepEqual([...trees.keys()].sort(),forms(all).sort());
console.log('25 set-union final pairs (7 disjoint). 18 shortest action orders collapse to 15 branch shapes.');
