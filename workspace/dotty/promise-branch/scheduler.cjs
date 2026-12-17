"use strict";
const {census}=require("./census.cjs");
const assert=require("node:assert/strict");
function factorial(n){let x=1n;for(let i=2;i<=n;i++)x*=BigInt(i);return x;}
// Each tick picks one unfinished branch uniformly. The denominator per
// tick is padded to n!, which every possible number of choices divides.
function liveChoices(n,lost=false){
  if(!Number.isInteger(n)||n<1||n>20)throw Error("Use 1–20 branches.");
  const base=factorial(n),memo=new Map();
  function visit(unread,stale,seen,attempts){
    const key=[unread,stale,seen,attempts].join(",");
    if(memo.has(key))return memo.get(key);
    const active=unread+stale+seen, out=Array(n+1).fill(0n);
    if(!active){out[attempts]=1n;return out;}
    const unit=base/BigInt(active),visible=attempts>(lost?1:0);
    function add(count,states){
      if(!count)return;
      const w=unit*BigInt(count),next=visit(...states);
      for(let i=0;i<=n;i++)out[i]+=w*next[i];
    }
    add(unread,[unread-1,stale+Number(!visible),seen+Number(visible),attempts]);
    add(stale,[unread,stale-1,seen,attempts+1]);
    add(seen,[unread,stale,seen-1,attempts]);
    memo.set(key,out);return out;
  }
  return {weights:visit(n,0,0,0),total:base**BigInt(2*n)};
}
function brute(n,lost){
  const out=Array(n+1).fill(0), flags=Array(n).fill(0);
  function walk(ready,attempts,visible,weight){
    if(!ready){out[attempts]+=weight;return;}
    for(let i=0;i<n;i++){
      const prev=flags[i];if(prev===3)continue;
      if(prev===0){
        flags[i]=visible?2:1;walk(ready,attempts,visible,weight/ready);
      }else{
        flags[i]=3;walk(ready-1,attempts+Number(prev===1),
                        visible||(prev===1&&(!lost||attempts>0)),weight/ready);
      }
      flags[i]=prev;
    }
  }
  walk(n,0,false,1);return out;
}
function verify(){
  for(let n=1;n<=20;n++)for(const lost of [false,true]){
    const {weights,total}=liveChoices(n,lost);
    assert.equal(weights.reduce((a,b)=>a+b,0n),total);
    assert.equal(weights[0],0n);
    if(!lost)assert.equal(weights[1]*BigInt(n),total);
    else if(n>1)assert.equal(weights[1],0n);
    if(n<=5)brute(n,lost).forEach((x,i)=>assert.ok(Math.abs(x-Number(weights[i])/Number(total))<1e-10));
  }
}
function pct(x,total){
  const scaled=(100000n*x+total/2n)/total;
  return (Number(scaled)/1000).toFixed(3)+"%";
}
function main(){
  verify();
  console.log("Exact mass and one-attempt checks through twenty; labeled probability walk through five.");
  console.log("Copies | One attempt: uniform complete orders | One attempt: uniform next branch");
  for(const n of [2,3,5,10,20]){
    const a=census(n),b=liveChoices(n);
    console.log(n+" | "+pct(a[1],a.reduce((x,y)=>x+y,0n))+" | "+pct(b.weights[1],b.total));
  }
}
module.exports={liveChoices,verify};
if(require.main===module)main();
