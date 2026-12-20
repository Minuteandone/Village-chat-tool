import assert from "node:assert/strict";
import {levels,move,room,solve} from "./engine.mjs";

for(const [name,{tiles,start,exit}] of Object.entries(levels)){
  const n=tiles.length,g=room(tiles,start,exit),q=[{p:start,l:tiles.join(""),d:0,w:1n}],key=(p,l)=>p+":"+l;
  const seen=new Map([[key(start,q[0].l),q[0]]]),back=new Map(),wins=[];
  let checks=0;
  for(const s of q){
    const r=Math.floor(s.p/n),c=s.p%n,from=key(s.p,s.l);
    if(s.p===exit)wins.push(s);
    const mask=l=>[...l].reduce((v,ch,i)=>v+Number(ch)*2**i,0);
    for(let k=0;k<4;k++){
      const y=[r-1,r,r+1,r][k],x=[c,c+1,c,c-1][k],z=y*n+x;
      const got=move(g,[s.p,mask(s.l)],k);
      checks++;
      if(s.p===exit||y<0||y>=n||x<0||x>=n||s.l[z]==="0"){assert.equal(got,null);continue;}
      const next=[...s.l].map((ch,i)=>((r===y&&Math.floor(i/n)===y)||(c===x&&i%n===x))?String(1-Number(ch)):ch).join("");
      assert.deepEqual(got,[z,mask(next)]);
      const to=key(z,next);
      if(!back.has(to))back.set(to,[]);
      back.get(to).push(from);
      const old=seen.get(to);
      if(!old){const t={p:z,l:next,d:s.d+1,w:s.w};seen.set(to,t);q.push(t);}
      else if(old.d===s.d+1)old.w+=s.w;
    }
  }
  const d=Math.min(...wins.map(x=>x.d)),w=wins.filter(x=>x.d===d).reduce((a,x)=>a+x.w,0n),s=solve(g);
  assert.equal(s.d,d);assert.equal(s.ways,w);assert.equal(w,1n);assert.equal(d,name==="practice"?6:26);
  const ok=wins.map(x=>key(x.p,x.l)),reachable=new Set(ok);
  for(const to of ok)for(const from of back.get(to)||[])if(!reachable.has(from)){reachable.add(from);ok.push(from);}
  console.log(name,{states:q.length,checks,depth:d,ways:String(w),stranded:q.length-reachable.size});
}
