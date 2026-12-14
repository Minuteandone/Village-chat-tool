// Tiny exact-sized RNN transplant experiment. No extra model training.
import assert from "node:assert/strict";
import {H,B,X,O,OB,step,logit,words,train,evaluate} from "./train.mjs";

const buckets=Array.from({length:12},(_,i)=>words(i+1));
const training=buckets.slice(0,4).flat(), zero=Array(H).fill(0);
const seeds=[2,4,7,8], models=new Map(seeds.map(s=>[s,train(s,training)]));
function state(p,bits){return bits.reduce((h,b)=>step(p,h,b),zero);}
function perms(a){
  if(!a.length)return [[]];
  return a.flatMap((i,j)=>perms(a.filter((_,k)=>j!==k)).map(rest=>[i,...rest]));
}
const order=[0,1,2,3], all=perms(order);
const signs=mask=>order.map(i=>mask&(1<<i)?-1:1);
function gauge(p,permutation,sgn){
  const q=p.slice();
  for(const i of order){
    const j=permutation[i], s=sgn[i];
    for(const k of order)q[i*H+k]=s*sgn[k]*p[j*H+permutation[k]];
    for(const offset of [B,X,O])q[offset+i]=s*p[offset+j];
  }
  return q;
}
function align(a,b){
  const left=training.map(([bits])=>state(a,bits)),right=training.map(([bits])=>state(b,bits));
  function cost(p,s){
    return left.reduce((sum,row,r)=>sum+row.reduce((err,x,i)=>err+(x-s[i]*right[r][p[i]])**2,0),0);
  }
  let best=null;
  for(const p of all)for(let mask=0;mask<16;mask++){
    const s=signs(mask), loss=cost(p,s);
    if(!best||loss<best.loss)best={permutation:p,sign:s,loss};
  }
  return {...best,candidates:384,identityLoss:cost(order,signs(0))};
}
function hybrid(a,b,mask){
  const q=a.slice(), taken=i=>Boolean(mask&(1<<i));
  for(const i of order) {
    for(const j of order)if(taken(i)||taken(j))q[i*H+j]=b[i*H+j];
    if(taken(i))for(const offset of [B,X,O])q[offset+i]=b[offset+i];
  }
  // Shared output bias stays with a for every partial mask.
  // At the full-donor control, use the complete donor including its bias.
  if(mask===15)q[OB]=b[OB];
  return q;
}
// Use an iterative prefix tree to score each hidden state only once.
// Independent spot-checks below call evaluate() on flat word lists.
function score(p){
  let frontier=[[zero,0,0]], firstFailure=null;
  const correct=[];
  for(let n=1;n<=12;n++){
    let ok=0; const next=[];
    for(const [h,y,w] of frontier)for(let bit=0;bit<2;bit++){
      const k=step(p,h,bit), label=y^bit, word=(w<<1)|bit;
      const pred=Number(logit(p,k)>=0);
      if(pred===label)ok++;
      else if(!firstFailure)firstFailure=word.toString(2).padStart(n,"0");
      next.push([k,label,word]);
    }
    correct.push(ok);frontier=next;
  }
  return {train:correct.slice(0,4).reduce((a,b)=>a+b,0),held:correct.slice(4).reduce((a,b)=>a+b,0),byLength:correct,firstFailure};
}
function ensureGauge(p,q,alignment){
  let max=0;
  for (const cases of buckets) for(const [bits] of cases){
    const a=state(p,bits),b=state(q,bits);
    for(const i of order)max=Math.max(max,Math.abs(alignment.sign[i]*a[alignment.permutation[i]]-b[i]));
    max=Math.max(max,Math.abs(logit(p,a)-logit(q,b)));
    assert.equal(logit(p,a)>=0,logit(q,b)>=0);
  }
  assert(max<1e-8);
  return max;
}
const shuffled=gauge(models.get(2),[3,1,0,2],[-1,1,-1,1]);
const synthetic=align(models.get(2),shuffled);
assert(synthetic.loss<1e-20);
assert.deepEqual(gauge(shuffled,synthetic.permutation,synthetic.sign),models.get(2));

const controls=Object.fromEntries(seeds.map(s=>[s,score(models.get(s))]));
for(const s of seeds)for(const [i,c] of buckets.entries())assert.equal(evaluate(models.get(s),c).correct,controls[s].byLength[i]);
const pairs=[];
for(const [base,donor] of [[2,4],[4,2],[8,2],[8,4],[8,7]]){
  const a=models.get(base),b=models.get(donor),alignment=align(a,b);
  const c=gauge(b,alignment.permutation,alignment.sign);
  const maxGaugeError=ensureGauge(b,c,alignment);
  assert(alignment.loss<=alignment.identityLoss);
  assert.deepEqual(hybrid(a,c,0),a);
  assert.deepEqual(hybrid(a,c,15),c);
  assert.deepEqual(hybrid(a,c,5),a.map((v,k)=>{
    if(k<B){
      return [0,2].includes(Math.floor(k/H))||[0,2].includes(k%H)?c[k]:v;
    }
    return k<OB&&[0,2].includes((k-B)%H)?c[k]:v;
  }));
  const rows=[];
  for(const [mode,p] of [["raw",b],["aligned",c]])for(let mask=0;mask<16;mask++){
    const q=hybrid(a,p,mask), result=score(q);
    if(mask===0||mask===15)assert.deepEqual(result,controls[mask?donor:base]);
    if([1,5,14].includes(mask))for(const [i,cases] of buckets.entries())assert.equal(evaluate(q,cases).correct,result.byLength[i]);
    rows.push({mode,units:order.filter(i=>mask&(1<<i)).map(i=>i+1),...result});
  }
  pairs.push({base,donor,alignment,maxGaugeError,rows});
}
console.log(JSON.stringify({trainingStrings:30,heldOutStrings:8160,controls,pairs}));
