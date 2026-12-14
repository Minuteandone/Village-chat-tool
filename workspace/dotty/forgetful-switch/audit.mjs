// Numeric enclosure, not a formally verified interval arithmetic implementation.
import {H,B,X,O,OB,step,logit,words,train,evaluate} from "./train.mjs";

const input=Array.from({length:4},(_,i)=>words(i+1)).flat();
const opts=[2,4,7,8].map(seed=>[seed,train(seed,input)]);
const PAD=1e-9;
const zero=()=>Array(H).fill(0);
function affine(lo,hi,w,b){
  let a=b,c=b;
  for(let j=0;j<w.length;j++){const x=w[j]*lo[j],y=w[j]*hi[j];a+=Math.min(x,y);c+=Math.max(x,y);}
  return [a-PAD,c+PAD];
}
function enclose(p,box,bit){
  const {lo,hi}=box;
  const result=lo.map((_,i)=>affine(lo,hi,p.slice(i*H,(i+1)*H),p[B+i]+p[X+i]*(2*bit-1)));
  return {lo:result.map(x=>Math.max(-1,Math.tanh(x[0])-PAD)),hi:result.map(x=>Math.min(1,Math.tanh(x[1])+PAD))};
}
function certificate(p,k){
  const boxes=new Map(), key=(y,s)=>y+":"+s;
  function widen(id,lo,hi,gap){
    let q=boxes.get(id);
    if(!q){q={lo:Array(H).fill(Infinity),hi:Array(H).fill(-Infinity)};boxes.set(id,q);}
    let changed=false;
    for(let i=0;i<H;i++){
      if(lo[i]<q.lo[i]){q.lo[i]=Math.max(-1,lo[i]-gap);changed=true;}
      if(hi[i]>q.hi[i]){q.hi[i]=Math.min(1,hi[i]+gap);changed=true;}
    }
    return changed;
  }
  const seeds=words(k).map(([bs,y])=>[key(y,bs.join("")),bs.reduce((h,b)=>step(p,h,b),zero())]);
  for(const [id,h] of seeds)widen(id,h,h,.00001);
  const suffix=(s,b)=>(s+b).slice(-k);
  let settled=false;
  for(let pass=1;pass<=300;pass++){
    let changed=false;
    for(const [id,q] of [...boxes]){
      const [y,s]=id.split(":");
      for(const b of [0,1]){
        const {lo,hi}=enclose(p,q,b);
        changed=widen(key(Number(y)^b,suffix(s,b)),lo,hi,.00001)||changed;
      }
    }
    if(!changed){settled=true;break;}
  }
  let margin=Infinity, clearance=Infinity, contained=true;
  for(const [id,q] of boxes){
    const [y,s]=id.split(":");
    const [a,b]=affine(q.lo,q.hi,p.slice(O,OB),p[OB]);
    margin=Math.min(margin,y==="1"?a:-b);
    for(const bit of [0,1]){
      const w=enclose(p,q,bit), dest=boxes.get(key(Number(y)^bit,suffix(s,bit)));
      for(let i=0;i<H;i++){
        const d=Math.min(w.lo[i]-dest.lo[i],dest.hi[i]-w.hi[i]);
        clearance=Math.min(clearance,d);
        if(d<0) contained=false;
      }
    }
  }
  return {k,settled,contained,margin,clearance,boxes:[...boxes]};
}
function trace(p,s){
  let h=zero(), parity=0;
  return [...s].map((c,i)=>{
    const bit=Number(c);parity^=bit;h=step(p,h,bit);
    return {prefix:s.slice(0,i+1),expected:parity,h:[...h],score:logit(p,h)};
  });
}
function rounded(o){return JSON.parse(JSON.stringify(o,(_,v)=>typeof v==="number"?Number(v.toFixed(10)):v));}
function audit(){
  const report=[];
  for(const [seed,p] of opts){
    const short=words(1).concat(words(2));
    if(evaluate(p,short).correct!==short.length)throw Error("initial check failed");
    const c=certificate(p,2);
    const isCertified=c.settled&&c.contained&&c.margin>0;
    if(isCertified!==[2,4].includes(seed))throw Error("closure result changed");
    function stateKey(bits,y){return y+":"+bits.join("");}
    if(isCertified){
      const m=new Map(c.boxes);
      for(const [bits,y] of words(2)){
        const q=m.get(stateKey(bits,y)), h=bits.reduce((a,b)=>step(p,a,b),zero());
        if(h.some((n,j)=>n<q.lo[j]||n>q.hi[j]))throw Error("box missed start");
      }
    }
    const t=trace(p,"10100"), alt=trace(p,"00100");
    report.push({seed,suffixLength:2,boxes:c.boxes.length,edges:c.boxes.length*2,contained:c.contained,minSignedLogit:c.margin,certifiedByPaddedNumericalCheck:isCertified,trace10100:t,trace00100:alt});
  }
  return rounded(report);
}

console.log(JSON.stringify(audit(),null,2));
