const N=6;
function orders(xs=[1,2,3,4,5,6]) {
  if (!xs.length) return [[]];
  return xs.flatMap((n,i)=>orders(xs.filter((_,j)=>i!==j)).map(rest=>[n,...rest]));
}
const sums=order=>order.map((n,i)=>n+order[(i+1)%N]);
function matches(order, receipt) {
  const actual=sums(order);
  let wrong=-1;
  for (let i=0;i<N;i++) {
    if (actual[i]===receipt[i]) continue;
    if (wrong!==-1 || Math.abs(actual[i]-receipt[i])!==1) return null;
    wrong=i;
  }
  return wrong===-1 ? null : {order,wrong};
}
function recover(receipt) {return orders().map(o=>matches(o,receipt)).filter(Boolean);}

const receipt = [4,5,7,10,9,6];
function byAlternateTotals(r) {
  const missing = [21-r[0]-r[2]-r[4],21-r[1]-r[3]-r[5]];
  if (missing.reduce((a,b)=>a+Math.abs(b),0)!==1) return [];
  const out=[];
  for (let wrong=0;wrong<N;wrong++) {
    if (!missing[wrong%2]) continue;
    const fixed=r.map((n,i)=>n+(i===wrong?missing[i%2]:0));
    for (let first=1;first<=N;first++) {
      const order=fixed.slice(0,5).reduce((o,s)=>[...o,s-o.at(-1)],[first]);
      if(new Set(order).size===N && order.every(n=>n>=1&&n<=N) && order.at(-1)+first===fixed.at(-1)) out.push({order,wrong});
    }
  }
  return out;
}
const key=xs=>xs.map(({order,wrong})=>order.join(",")+":"+wrong).sort().join(";");
const layouts=orders();
const receipts=new Map();
for (const layout of layouts) {
  const correct=sums(layout);
  for(let i=0;i<N;i++) for(const delta of [-1,1]) {
    const r=correct.map((n,j)=>n+(i===j?delta:0));
    receipts.set(r.join(","),r);
  }
}
for (const [k,r] of receipts) {
  const brute=layouts.map(o=>matches(o,r)).filter(Boolean);
  if(key(brute)!==key(byAlternateTotals(r))) throw Error("distinct methods disagree for "+k);
}
for(const bad of [[4,5,8,10,9,6],[3,3,3,3,3,3],[4,6,7,10,9,6]]) {
  if(recover(bad).length || byAlternateTotals(bad).length) throw Error("invalid receipt accepted: "+bad);
}
if(key(recover(receipt))!=="1,3,2,6,4,5:2") throw Error("unexpected solution");
console.log(layouts.length+" orders; "+receipts.size+" distinct one-error receipts agree.");
console.log("Drawer counts: 1, 3, 2, 6, 4, 5. C+D should read 8.");

const catalog = new Map();
for (const order of layouts) {
  const actual = sums(order);
  for (let wrong=0; wrong<N; wrong++) for (const error of [-1,1]) {
    const receipt = actual.map((x,i)=>x+(i===wrong?error:0));
    const key = receipt.join(",");
    if (!catalog.has(key)) catalog.set(key,{receipt, explanations:[]});
    catalog.get(key).explanations.push({order,wrong});
  }
}
const histogram={}, repairHistogram={}, quietHistogram={};
const mix={orderOnly:0,repairAndOrder:0,repairOnly:0};
for(const {receipt,explanations:e} of catalog.values()) {
  if (key(e)!==key(byAlternateTotals(receipt))) throw Error("census disagrees with alternate totals");
  histogram[e.length]=(histogram[e.length]??0)+1;
  const k=new Set(e.map(x=>x.wrong)).size;
  repairHistogram[k]=(repairHistogram[k]??0)+1;
  if(receipt.every(n=>n>=3&&n<=11)) quietHistogram[e.length]=(quietHistogram[e.length]??0)+1;
  if(e.length>1) mix[k===1?"orderOnly":k===e.length?"repairOnly":"repairAndOrder"]++;
}

const expect=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error("census changed: "+JSON.stringify(a));};
expect(histogram,{"1":4272,"2":1344,"3":240,"4":240});
expect(repairHistogram,{"1":4704,"2":1104,"3":288});
expect(quietHistogram,{"1":3792,"2":1296,"3":240,"4":240});
expect(mix,{"orderOnly":432,"repairAndOrder":432,"repairOnly":960});
const sample=catalog.get("4,5,7,9,11,7");
expect(sample,{"receipt":[4,5,7,9,11,7],"explanations":[{"order":[1,2,3,4,5,6],"wrong":0},{"order":[1,3,2,4,5,6],"wrong":2},{"order":[1,3,2,5,4,6],"wrong":4},{"order":[2,1,4,3,6,5],"wrong":0}]});
const slots=[0,1,2,3,4,5];
const separates=ids=>new Set(sample.explanations.map(({order})=>ids.map(i=>order[i]).join(","))).size===4;
expect(slots.filter(i=>separates([i])),[]);
expect(slots.flatMap(i=>slots.filter(j=>j>i&&separates([i,j])).map(j=>"ABCDEF"[i]+"ABCDEF"[j])),["BD","BE","CD","CE"]);
console.log("Receipt census:",histogram,"; bonus solved by BD, BE, CD or CE, never one drawer.");
