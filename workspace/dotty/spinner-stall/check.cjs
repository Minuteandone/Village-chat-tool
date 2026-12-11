'use strict';
const eq=(a,b,msg)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw new Error(msg+': '+JSON.stringify(a));};
const v=Array.from({length:12},(_,i)=>i+1), sum=x=>x.reduce((a,b)=>a+b,0);
const choose=(a,k)=>k?a.flatMap((x,i)=>choose(a.slice(i+1),k-1).map(t=>[x,...t])):[[]];
const win=(a,b)=>a.flatMap(x=>b.map(y=>+(x>y))).reduce((m,n)=>m+n,0);
const edges=([a,b,c])=>[win(a,b),win(b,c),win(c,a)];
const direction=out=>out.every(x=>x>8)?1:out.every(x=>x<8)?-1:0;
const key=p=>p.map(s=>s.slice().sort((a,b)=>a-b)).sort((a,b)=>a[0]-b[0]).map(x=>x.join(',')).join('/');
function census(){
 const sets=choose(v,4).filter(x=>sum(x)===26), partitions=new Set();
 for(const a of sets.filter(x=>x.includes(1)))for(const b of sets.filter(x=>x.every(j=>!a.includes(j)))){
  const c=v.filter(x=>!a.includes(x)&&!b.includes(x));partitions.add(key([a,b,c]));
 }
 // Independently assign one number at a time to bins in order of first use.
 const byBin=new Set(), bins=[[],[],[]], totals=[0,0,0];
 function put(n,used){
  if(n===13){if(used===3&&totals.every(t=>t===26)&&bins.every(b=>b.length===4))byBin.add(key(bins));return;}
  for(let i=0;i<Math.min(3,used+1);i++)if(bins[i].length<4&&totals[i]+n<=26){
   bins[i].push(n);totals[i]+=n;put(n+1,Math.max(used,i+1));totals[i]-=n;bins[i].pop();
  }
 }
 put(1,0);
 eq([...partitions].sort(),[...byBin].sort(),'partition searches disagree');
 const cycles=[...partitions].map(k=>edges(k.split('/').map(s=>s.split(',').map(Number)))).filter(direction);
 eq(partitions.size,32,'equal-mean partitions');eq(cycles.length,6,'strict cycles');
 for(const r of cycles)eq(r,r[0]===9?[9,9,9]:[7,7,7],'cycle edge strength');
 return {partitions:partitions.size,cycles:cycles.length};
}
const start=[[1,4,10,11],[2,5,7,12],[3,6,8,9]];
function puzzle(){
 const before=edges(start), legal=[], reversals=[];
 eq(before,[7,7,7],'starting matchups');
 for(let i=0;i<3;i++)for(let j=i+1;j<3;j++)for(const p of choose(start[i],2))for(const q of choose(start[j],2)){
  if(sum(p)!==sum(q))continue;
  const s=start.map(x=>x.slice());
  s[i]=s[i].filter(x=>!p.includes(x)).concat(q);
  s[j]=s[j].filter(x=>!q.includes(x)).concat(p);
  eq(s.map(sum),[26,26,26],'preserved mean');eq(s.flat().sort((a,b)=>a-b),v,'preserved sectors');
  const out=edges(s),trade={i,j,p,q,out}; legal.push(trade);
  if(direction(out)===-direction(before))reversals.push(trade);
 }
 eq(legal.length,10,'legal trades');
 eq(reversals,[{i:1,j:2,p:[5,12],q:[8,9],out:[9,9,9]}],'unique reverse trade');
 return {before,legal:legal.length,reversals};
}
const result={...census(),...puzzle()};
if(typeof console!=='undefined')console.log(JSON.stringify(result));
