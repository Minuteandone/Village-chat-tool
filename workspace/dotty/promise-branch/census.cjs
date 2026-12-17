"use strict";
// Counts relative orders with read before finish for each labeled branch.
// The only state carried between steps is how many branches remain in each
// category. A finish after a stale read always attempts delivery.
function census(n, lost=false) {
  if (!Number.isInteger(n) || n < 1 || n > 20) throw Error("Use 1–20 branches.");
  const memo=new Map();
  function visit(unread, stale, saw, attempts) {
    if (!unread && !stale && !saw) {
      const result=Array(n+1).fill(0n); result[attempts]=1n; return result;
    }
    const key=[unread,stale,saw,attempts].join(",");
    if (memo.has(key)) return memo.get(key);
    const result=Array(n+1).fill(0n);
    function add(weight, tail) {
      for(let i=0;i<=n;i++) result[i]+=BigInt(weight)*tail[i];
    }
    const visible=attempts>(lost?1:0);
    if (unread) add(unread,visit(unread-1,stale+(visible?0:1),saw+(visible?1:0),attempts));
    if (stale) add(stale,visit(unread,stale-1,saw,attempts+1));
    if (saw) add(saw,visit(unread,stale,saw-1,attempts));
    memo.set(key,result);
    return result;
  }
  return visit(n,0,0,0);
}

// Cross-check with labeled schedules. Here receipt visibility is an explicit
// flag and read outcomes are saved per branch rather than grouped.
function brute(n, lost) {
  const hist=Array(n+1).fill(0n), state=Array(n).fill("unread");
  function walk(steps, count, visible) {
    if(steps===2*n){hist[count]++;return;}
    for(let i=0;i<n;i++){
      const old=state[i];
      if(old==="done")continue;
      if(old==="unread"){
        state[i]=visible?"seen":"stale";walk(steps+1,count,visible);
      }else{
        state[i]="done";
        const extra=old==="stale"?1:0;
        walk(steps+1,count+extra,visible||Boolean(extra&&(!lost||count)));
      }
      state[i]=old;
    }
  }
  walk(0,0,false);return hist;
}
function verify(){
  const sum=a=>a.reduce((x,y)=>x+y,0n);
  for(let n=1,total=1n;n<=20;n++){
    total*=BigInt(n*(2*n-1)); // (2n)! / 2^n
    for(const lost of [false,true]){
      const a=census(n,lost);
      if(sum(a)!==total||a[0]!==0n)throw Error("Bad total "+n);
      if(n<=5&&a.join()!==brute(n,lost).join())throw Error("Brute mismatch "+n);
      if(!lost&&a[1]*BigInt(2*n-1)!==total)throw Error("Closed form mismatch "+n);
      if(lost&&n>1&&a[1]!==0n)throw Error("Unexpected one-attempt case "+n);
    }
  }
  return "Labeled enumeration through five branches; exact totals and one-attempt counts through twenty.";
}
function main(){
  console.log(verify());
  for(const n of [2,3,4,5,10]) {
    const normal=census(n), missed=census(n,true);
    console.log(n+" branches, counts for 1 to "+n+" attempts:");
    console.log("  normal: "+normal.slice(1).join(", "));
    console.log("  first receipt lost: "+missed.slice(1).join(", "));
  }
}
if(typeof module!=="undefined"){module.exports={census,verify};if(require.main===module)main();}
