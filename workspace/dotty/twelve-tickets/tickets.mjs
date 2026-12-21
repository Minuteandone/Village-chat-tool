function propagate(n, seed, generations, anchor){
  if(!Number.isInteger(n)||n<2||n>30||!Number.isInteger(seed)||seed<0||seed>n||!Number.isInteger(generations)||generations<0||generations>200||!Number.isInteger(anchor)||anchor<0||anchor>4)throw new RangeError("invalid experiment settings");
  const base=BigInt(4*n), rowWeight=base**BigInt(n), choose=[1n];
  for(let k=1;k<=n;k++)choose.push(choose[k-1]*BigInt(n-k+1)/BigInt(k));
  const trans=Array.from({length:n+1},(_,i)=>{
    const p=BigInt((4-anchor)*i+anchor*seed);
    return choose.map((c,k)=>c*p**BigInt(k)*(base-p)**BigInt(n-k));
  });
  if(trans.some(s=>s.reduce((t,x)=>t+x,0n)!==rowWeight))throw Error("bad transition");
  let counts=choose.map((_,i)=>i===seed?1n:0n), denom=1n;
  const snapshots=[];
  for(let g=0;g<=generations;g++){
    snapshots.push({counts,denom});
    if(g===generations)break;
    counts=counts.map((_,k)=>trans.reduce((t,row,i)=>t+row[k]*counts[i],0n));
    denom*=rowWeight;
    if(counts.reduce((t,x)=>t+x,0n)!==denom)throw Error("bad probability total");
  }
  return snapshots;
}

function experiment(n=12,seeds=[8,3,1],generations=20,anchor=0){
  if(seeds.reduce((p,v)=>p+v,0)!==n||seeds.some(v=>v<1))throw new RangeError("starting sample must cover every label");
  const rare=seeds.indexOf(Math.min(...seeds)), curves=seeds.map(s=>propagate(n,s,generations,anchor));
  const decimal=(a,b)=>Number((1000000n*a+b/2n)/b)/1e6;
  return curves[0].map(({denom},g)=>{
    const rows=curves.map(c=>c[g].counts);
    const gone=rows.reduce((t,r)=>t+r[0],0n);
    const one=rows.reduce((t,r)=>t+r[n],0n);
    return {generation:g,rareAbsent:decimal(rows[rare][0],denom),expectedLabels:decimal(BigInt(seeds.length)*denom-gone,denom),oneLabel:decimal(one,denom)};
  });
}

function verify(){
  const check=(b,s)=>{if(!b)throw Error(s);};
  // Independent tiny transfer: explicitly enumerate ordered successes/failures.
  for(let seed=0;seed<=3;seed++)for(let anchor=0;anchor<=4;anchor++){
    let slow=[0n,0n,0n,0n];slow[seed]=1n;
    const analytic=propagate(3,seed,5,anchor);
    for(let g=0;g<=5;g++){
      check(slow.every((v,i)=>v===analytic[g].counts[i]),"enumeration mismatch");
      const next=[0n,0n,0n,0n];
      for(let i=0;i<=3;i++)for(let draws=0;draws<8;draws++){
        let hits=0, weight=1n;
        for(let r=0;r<3;r++){const yes=(draws>>r)&1, p=BigInt((4-anchor)*i+anchor*seed);hits+=yes;weight*=yes?p:12n-p;}
        next[hits]+=slow[i]*weight;
      }
      slow=next;
    }
  }
  for(let anchor=0;anchor<=4;anchor++)for(const {counts,denom} of propagate(12,1,20,anchor))
    check(counts.reduce((a,b,i)=>a+BigInt(i)*b,0n)===denom,"rare-label expectation shifted");
  const pure=experiment(), anchored=experiment(12,[8,3,1],20,1);
  check(pure[20].rareAbsent>anchored[20].rareAbsent&&pure[20].oneLabel>anchored[20].oneLabel,"comparison mismatch");
  check(experiment(12,[8,3,1],20,4).slice(1).every((r,_,rs)=>r.rareAbsent===rs[0].rareAbsent),"full reference should be stationary after generation 1");
  return {pure,anchored};
}

export {propagate,experiment,verify};
if (process.argv[1] && import.meta.url === (await import('node:url')).pathToFileURL(process.argv[1]).href) {
  console.log(JSON.stringify(verify(), null, 2));
}
