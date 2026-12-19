'use strict';
const assert = require('node:assert/strict');
const {rooms,key,move,search,matching,cli} = require('./tide.cjs');

// Enumerate predecessors using the resulting source count to infer the old direction.
// A predecessor cannot have used the displayed direction when its source is now empty.
function predecessors(s) {
  const states = [];
  const n = s.water.length;
  for (let from=0;from<n;from++) {
    if (s.water[from]>=3) continue;
    const oldWind = s.water[from]===0 ? -s.wind : s.wind;
    const to = (from+oldWind+n)%n;
    if (s.water[to]===0) continue;
    const water=s.water.slice();
    ++water[from]; --water[to];
    states.push({water,wind:oldWind});
  }
  return states;
}
function backward(goal) {
  const ends = [1,-1].map(wind=>({water:goal,wind}));
  const seen = new Map(ends.map(state=>[key(state),{distance:0,ways:1}]));
  for (let i=0;i<ends.length;i++) {
    const next=ends[i], target=seen.get(key(next));
    for (const prior of predecessors(next)) {
      const k=key(prior), old=seen.get(k), d=target.distance+1;
      if (!old) {seen.set(k,{distance:d,ways:target.ways});ends.push(prior);}
      else if (old.distance===d) old.ways+=target.ways;
    }
  }
  return seen;
}
let actions=0, positions=0;
for (const [name,{start,goal}] of Object.entries(rooms)) {
  const reachable=search(start), back=backward(goal);
  const answer=matching(reachable,goal), proof=back.get(key(start));
  const distance=name==='inlet'?3:10;
  assert.deepEqual(proof,{distance,ways:1});
  assert.deepEqual({distance:answer.distance,ways:answer.ways},proof);
  let worst=0, oneWay=0;
  for (const n of reachable.values()) {
    positions++;
    const fromHere=matching(search(n.state),goal);
    const toHere=back.get(key(n.state));
    assert.ok(toHere, 'A reachable position cannot reach the target');
    assert.deepEqual({distance:fromHere.distance,ways:fromHere.ways},toHere);
    worst=Math.max(worst,toHere.distance);
    for (let i=0;i<n.state.water.length;i++) {
      actions++;
      const next=move(n.state,i);
      const water=n.state.water, to=(i+n.state.wind+water.length)%water.length;
      assert.equal(Boolean(next),water[i]>0&&water[to]<3);
      if (!next) continue;
      if (!next.water.some((_,j) => { const r=move(next,j); return r && key(r)===key(n.state); })) oneWay++;
      assert.equal(next.water.reduce((a,v)=>a+v,0),water.reduce((a,v)=>a+v,0));
      assert.ok(next.water.every(v=>v>=0&&v<=3));
      assert.ok(predecessors(next).some(p=>key(p)===key(n.state)));
    }
    for (const pred of predecessors(n.state)) {
      const edges=pred.water.map((_,i)=>move(pred,i)).filter(Boolean);
      assert.ok(edges.some(e=>key(e)===key(n.state)));
    }
  }
  assert.equal(worst,name==='inlet'?4:10);
  assert.equal(oneWay,name==='inlet'?30:690);
  const trace=[];
  assert.equal(cli([name,...answer.route.map(i=>String.fromCharCode(65+i))],s=>trace.push(s)),0);
  assert.equal(trace.at(-1),'Dock ready.');
  console.log(name,reachable.size,'states;',distance,'transfers, unique shortest');
}
assert.equal(cli(['inlet','Z'],()=>{}),1);
assert.equal(cli(['constructor'],()=>{}),1);
console.log(actions,'source choices checked in both directions');
console.log(positions,'reachable positions, all with a route to the target');
