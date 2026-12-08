import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {inspect, flip, repairs, planes} from "./shadows.mjs";

const cases = JSON.parse(readFileSync(new URL("./cases.json", import.meta.url), "utf8"));
const board = m => [0,1].map(r => [0,1].map(c => m & (1 << (r*2+c)) ? "#" : ".").join(""));
const signature = ([a,b,c]) => a | (b << 4) | (c << 8);
const real = new Set();
const pairs = [new Set(),new Set(),new Set()];
for (let solid=0; solid<256; solid++) {
  const projection = [0,0,0];
  for (let i=0; i<8; i++) if (solid & (1<<i)) {
    const [x,y,z] = [i&1,(i>>1)&1,(i>>2)&1];
    projection[0] |= 1 << (y*2+x);
    projection[1] |= 1 << (z*2+x);
    projection[2] |= 1 << (z*2+y);
  }
  real.add(signature(projection));
  projection.forEach((_,j) => pairs[j].add(signature(projection.map((m,k) => j===k?0:m))));
}
let pairwiseOnly = 0;
for (let i=0; i<4096; i++) {
  const masks = [i&15,(i>>4)&15,i>>8];
  const views = Object.fromEntries(planes.map((p,j)=>[p,board(masks[j])]));
  const fits = inspect(views).possible;
  assert.equal(fits,real.has(i));
  const fitsPair = planes.map((p,j) => {
    const result = inspect(views,p).possible;
    assert.equal(result, pairs[j].has(signature(masks.map((m,k)=>j===k?0:m))));
    return result;
  });
  if (!fits && fitsPair.every(Boolean)) pairwiseOnly++;
  const expected = fits ? [] : Array.from({length:12},(_,j)=>j).filter(j=>real.has(i^(1<<j)));
  const actual = repairs(views).map(({plane,row,col})=>planes.indexOf(plane)*4+row*2+col);
  assert.deepEqual(actual,expected);
}
assert.ok(pairwiseOnly > 0);
const hard = cases.threeFittingPairs;
const original = structuredClone(hard);
assert.equal(inspect(hard).possible,false);
assert.deepEqual(inspect(hard).missing,[{plane:"xy",row:3,col:2},{plane:"xz",row:2,col:2}]);
assert.ok(planes.every(p=>inspect(hard,p).possible));
const answer = repairs(hard);
assert.deepEqual(answer.map(({cubes,...edit})=>edit),[{plane:"yz",row:2,col:3,value:"#"}]);
assert.equal(answer[0].cubes.length,9);
assert.deepEqual(hard,original);
assert.equal(inspect(flip(hard,"yz",2,3)).possible,true);
assert.equal(inspect(cases.allDark).possible,true);
assert.deepEqual(inspect(cases.allDark).cubes,[]);
assert.equal(inspect(cases.closedLoop).possible,false);
assert.throws(()=>inspect({...hard,xy:["oops"]}),TypeError);
assert.throws(()=>inspect(hard,"zx"),TypeError);
assert.throws(()=>flip(hard,"xy",0,4),RangeError);
console.log(`4,096 triples; 12,288 pairs; ${real.size} possible triples; ${pairwiseOnly} pairwise-only triples; repair sets matched exactly.`);
