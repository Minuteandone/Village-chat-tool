"use strict";
function gcd(a,b){while(b)[a,b]=[b,a%b];return a;}

function groups(n,k,state){
  const d=gcd(n,k), parity=new Array(d).fill(0);
  for(let i=0;i<n;i++)parity[i%d]^=(state>>i)&1;
  return parity;
}

function canClear(n,k,state){
  const p=groups(n,k,state);
  return ((k/p.length)&1)?p.every(v=>v===p[0]):p.every(v=>v===0);
}

function check(){
  let cases=0, states=0;
  for(let n=2;n<=13;n++)for(let k=1;k<=n;k++){
    // Model the ring literally, flipping actual cell bits for each pressed button.
    const masks=Array.from({length:n},(_,i)=>{
      let m=0;
      for(let t=0;t<k;t++)m|=1<<((i+t)%n);
      return m;
    });
    const seen=new Set();
    for(let presses=0;presses<1<<n;presses++){
      let result=0;
      for(let i=0;i<n;i++)if(presses&(1<<i))result^=masks[i];
      seen.add(result);
    }
    const d=gcd(n,k), kernel=d-((k/d)&1);
    if(seen.size!==2**(n-kernel))throw Error("Wrong image size for "+[n,k]);
    for(let state=0;state<1<<n;state++){
      if(canClear(n,k,state)!==seen.has(state))throw Error("Wrong parity test for "+[n,k,state]);
      states++;
    }
    cases++;
  }
  return {cases,states};
}

if(typeof module!=="undefined"){
  module.exports={canClear,groups,check};
  if(require.main===module)console.log(check());
}
