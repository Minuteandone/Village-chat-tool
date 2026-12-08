import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {census} from "./census.mjs";
import {inspect, flip, planes} from "./shadows.mjs";

const cases=JSON.parse(readFileSync(new URL("cases.json",import.meta.url),"utf8"));
const m=cubes=>cubes.map(c=>c.join(",")).sort();
const fixture=cases.threeFittingPairs;
const fixed=flip(fixture,"yz",2,3);
const a=census(fixed);
assert.deepEqual(a.byCount,[0,0,0,0,0,0,0,2,3,1]);
assert.equal(a.minimum,7);
assert.deepEqual(a.examples.map((v,i)=>m(v).filter(k=>!m(a.examples[1-i]).includes(k))).sort(),[["1,3,1"],["1,3,2"]]);
assert.equal(census(fixture).minimum,null);
assert.deepEqual(planes.map(p=>census(fixture,p).total),[7,1,175]);

// Independent oracle: enumerate all eight cube positions, not the maximal
// candidate stack, and histogram the projections they actually cast.
const counts=new Map();
for(let mask=0;mask<256;mask++){
  const b=[0,0,0];let n=0;
  for(let i=0;i<8;i++)if(mask>>i&1){
    const x=i&1,y=i>>1&1,z=i>>2;
    b[0]|=1<<(y*2+x);b[1]|=1<<(z*2+x);b[2]|=1<<(z*2+y);
    n++;
  }
  for(let ignore=-1;ignore<3;ignore++){
    const key=ignore+"/"+b.map((x,i)=>i===ignore?0:x).join("/");
    if(!counts.has(key))counts.set(key,Array(9).fill(0));
    counts.get(key)[n]++;
  }
}
let checked=0;
const board=m=>[0,1].map(y=>[0,1].map(x=>m>>(2*y+x)&1?"#":".").join(""));
for(let i=0;i<4096;i++){
  const b=[i&15,i>>4&15,i>>8];
  const views=Object.fromEntries(planes.map((p,j)=>[p,board(b[j])]));
  for(let ignored=-1;ignored<3;ignored++){
    const expected=counts.get(ignored+"/"+b.map((x,j)=>j===ignored?0:x).join("/"))??Array(9).fill(0);
    const r=census(views,planes[ignored]??null);
    assert.equal(r.total,expected.reduce((a,b)=>a+b,0));
    assert.deepEqual(Array.from({length:9},(_,k)=>r.byCount[k]??0),expected);
    const first=expected.findIndex(Boolean);
    assert.equal(r.minimum,first===-1?null:first);
    checked++;
  }
}
const full=Object.fromEntries(planes.map(p=>[p,["###","###","###"]]));
assert.throws(()=>census(full),RangeError);
assert.deepEqual(census(cases.allDark).examples,[[]]);
console.log(checked.toLocaleString("en-US")+" census histograms matched; repaired exhibit has six sculptures and two minimum stacks.");
