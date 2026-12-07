const assert = require("node:assert/strict");
const {levels,board,echo,possibilities,start,act} = require("./core.js");
let signatures = 0, branches = 0;
function groups(pairs, key) {
  const groups = new Map();
  for (const p of pairs) {
    const k=key(p);
    groups.set(k,[...(groups.get(k)||[]),p]);
  }
  return [...groups.values()];
}
levels.forEach((l,i)=>{
  // Compare every BFS echo with Floyd-Warshall distances computed from scratch.
  const loc={}; const tiles=[];
  l.rows.forEach((r,y)=>[...r].forEach((c,x)=>{
    if(c!=="#") {loc[c]=tiles.length;tiles.push([x,y]);}
  }));
  const d=tiles.map(([a,b],j)=>tiles.map(([x,y],k)=>j===k?0:Math.abs(x-a)+Math.abs(y-b)===1?1:Infinity));
  for(let k=0;k<d.length;k++) for(let a=0;a<d.length;a++) for(let b=0;b<d.length;b++)
    d[a][b]=Math.min(d[a][b],d[a][k]+d[k][b]);
  for (const station of l.probes) for (const pair of l.pairs) {
    assert.deepEqual(echo(l,station,pair),[...pair].map(s=>d[loc[station]][loc[s]]).sort((a,b)=>a-b));
    signatures++;
  }
  function adaptive(pairs,pool,remaining) {
    branches++;
    return pairs.length===1 || remaining>0 && pool.some(p=>groups(pairs,w=>echo(l,p,w).join()).every(g=>
      adaptive(g,pool.filter(q=>q!==p),remaining-1)));
  }
  function fixed(seq,from) {
    if(seq.length===l.budget) return groups(l.pairs,p=>seq.map(s=>echo(l,s,p).join()).join("/")).length===l.pairs.length;
    return l.probes.slice(from).some((p,n)=>fixed([...seq,p],from+n+1));
  }
  assert(adaptive(l.pairs,l.probes,l.budget),l.name+" budget not enough");
  assert(!adaptive(l.pairs,l.probes,l.budget-1),l.name+" budget too large");
  assert(!fixed([],0),l.name+" allows a universal fixed route");
  let s=start(l);
  assert.equal(act(s,"ping","?").state,s);
  assert.equal(act(s,"guess","33").state,s);
  // Some routes differ by result. Find a workable route, not just a hardcoded guess.
  function plan(state) {
    if (possibilities(l,state.heard).length===1) return state;
    if(!state.left) return;
    for(const p of l.probes.filter(p=>!state.heard.some(h=>h.station===p))) {
      const done=plan(act(state,"ping",p).state);
      if(done) return done;
    }
  }
  s=plan(s);
  assert(s);
  assert.deepEqual(possibilities(l,s.heard),[l.target]);
  assert.equal(s.left,0,"authored target should use the full budget");
  assert.equal(act(s,"ping",s.heard[0].station).state,s);
  assert.equal(act(s,"ping",l.probes.find(p=>!s.heard.some(h=>h.station===p))).state,s);
  const wrong=act(s,"guess",l.pairs.find(p=>p!==l.target)).state;
  assert.equal(wrong.result,"missed");
  assert.equal(act(wrong,"guess",l.target).state,wrong);
  assert.equal(act(wrong,"reset").state.left,l.budget);
  assert.equal(act(s,"guess",[...l.target].reverse().join(" ")).state.result,"found");
  console.log(l.name+": "+l.pairs.length+" possible hiding pairs; adaptive budget "+l.budget+
    "; winning authored route "+s.heard.map(h=>h.station).join(" → "));
});
assert.throws(()=>board({name:"broken",rows:["A#1","##2"],target:"12",budget:1}),/Disconnected/);
assert.throws(()=>board({name:"broken",rows:["AA1","..2"],target:"12",budget:1}),/Repeated/);
console.log(signatures+" echo signatures and "+branches+" adaptive search calls checked.");
