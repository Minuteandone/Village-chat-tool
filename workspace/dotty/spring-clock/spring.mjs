// Spring Clock: a unit, undamped oscillator, x''=-x.
const START={x:1,v:0};
const H=.45, BATCH=5, FRAMES=14;
const step=(s,h)=>{const v=s.v-h*s.x;return {x:s.x+h*v,v}};
const exact=t=>({x:Math.cos(t),v:-Math.sin(t)});
const energy=({x,v})=>(x*x+v*v)/2;
const modified=({x,v},h)=>(x*x+v*v-h*x*v)/2;
function march(stepSize, ticks){
 const out=[START];for(let i=1;i<=ticks;i++)out.push(step(out[i-1],stepSize));return out;
}
function grouped(batches){
 let state=START,count=0;const out=[state];
 for(const n of batches){for(let i=0;i<n;i++){state=step(state,H);out.push(state);count++}}
 return {out,count};
}
function collect(){
 const fine=march(H,FRAMES*BATCH), coarse=march(H*BATCH,FRAMES);
 return coarse.map((big,k)=>{
  const t=k*BATCH*H, small=fine[k*BATCH], real=exact(t);
  return {frame:k,t,small:{...small,energy:energy(small)},big:{...big,energy:energy(big)},exact:{...real,energy:energy(real)}};
 });
}
function audit(){
 const final=FRAMES*BATCH, base=march(H,final);
 const patterns=[[1],[5],[1,7,2,9,8]];
 for(const pattern of patterns){
  const batches=[];let pending=final;
  while(pending){const n=Math.min(pending,pattern[batches.length%pattern.length]);batches.push(n);pending-=n}
  const g=grouped(batches);
  if(g.count!==final||!g.out.every((x,i)=>x.x===base[i].x&&x.v===base[i].v))throw Error("Batching changed state");
 }
 let min=Infinity,max=-Infinity,modifiedError=0;
 for(const s of base){
  min=Math.min(min,energy(s));max=Math.max(max,energy(s));
  modifiedError=Math.max(modifiedError,Math.abs(modified(s,H)-.5));
 }
 const tolerance=1e-12;
 if(modifiedError>tolerance||min<.5/(1+H/2)-tolerance||max>.5/(1-H/2)+tolerance)throw Error("Invariant or energy bounds");
 const rows=collect(), firstCoarseOver100=rows.find(r=>r.big.energy>100);
 if(!firstCoarseOver100||rows.some(r=>Math.abs(r.exact.energy-.5)>tolerance))throw Error("Reference check");
 const h=H*BATCH, trace=2-h*h;
 const unstableMagnitude=Math.abs((trace-Math.sqrt(trace*trace-4))/2);
 return {smallStep:H,largeStep:h,frameCount:rows.length,ticks:final,finalTime:final*H,
  tickSchedulesBitIdentical:patterns,energyRange:{min,max},modifiedError,
  coarseUnstableEigenvalueMagnitude:unstableMagnitude,
  firstCoarseOver100:{frame:firstCoarseOver100.frame,t:firstCoarseOver100.t,energy:firstCoarseOver100.big.energy}};
}

const result={report:audit(),frames:collect()};
if(process.argv.includes("--write")){
 const {writeFileSync}=await import("node:fs");
 writeFileSync(new URL("frames.json",import.meta.url),JSON.stringify(result,null,2)+"\n");
}
console.log(JSON.stringify(result.report,null,2));
