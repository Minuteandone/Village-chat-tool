import assert from "node:assert/strict";
import {boards,room,solve,advance,won,keys} from "./engine.mjs";

const independent = ({A,B},wait)=>{const W=A[0].length,H=A.length,f=A.join(""),g=B.join(""),N=f.length;const go=(p,k,map)=>{const q=[p-W,p+1,p+W,p-1,p][k];return q>=0&&q<N&&((k!==1&&k!==3)||Math.floor(q/W)===Math.floor(p/W))&&map[q]!=="#"?q:p};const pack=(a,b,c)=>a+b*N+c*N*N;const start=pack(f.indexOf("S"),g.indexOf("S"),4),goal=pack(f.indexOf("X"),g.indexOf("X"),0),seen=new Set([start]);let layer=new Map([[start,1n]]), edges=0;for(let d=0;layer.size;d++){let n=0n;for(const [s,v] of layer)if(s%(N*N)===goal)n+=v;if(n)return {depth:d,ways:String(n),states:seen.size,edges};const next=new Map();for(const [s,v] of layer){const [a,b,c]=[s%N,Math.floor(s/N)%N,Math.floor(s/(N*N))];for(let k=0;k<(wait?5:4);k++){let x=go(a,k,f),y=go(b,c,g);if(y!==b&&g[y]==="G"&&f[x]!=="P")y=b;const z=pack(x,y,k);edges++;if(!seen.has(z))next.set(z,(next.get(z)??0n)+v);}}for(const k of next.keys())seen.add(k);layer=next;}return {depth:null,states:seen.size,edges}};

for(const [name,data] of Object.entries(boards)){
  const g=room(data.A,data.B), s=solve(g), audit=independent(data,true);
  assert.equal(s.depth,name==="practice"?6:19);
  assert.equal(s.ways,1n);
  assert.equal(audit.depth,s.depth);
  assert.equal(audit.states,s.states);
  assert.equal(audit.ways,String(s.ways));
  if(name==="main") {
    const noWait=independent(data,false);
    assert.equal(noWait.depth,null);
    assert.equal(noWait.states,599);
  }
  let t=g.start,crossed=false;
  for(const key of s.path){
    assert(!won(g,t));
    t=advance(g,t,keys.indexOf(key));
    crossed ||= t[1]===g.gate;
  }
  assert(won(g,t) && crossed);
  console.log(name, audit);
}
