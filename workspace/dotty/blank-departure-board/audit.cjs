"use strict";
const assert = require("node:assert/strict");
const edges = ["1C 2T 3S", "0S 3T 4C", "1T 4S 5C", "0T 2S 5C", "0C 3S 5T", "1S 2C 4T"].map(row=>row.split(" "));
const routes = [];
for(let sequence=0; sequence<243; sequence++){
  let choices=sequence, dock=0;
  const arrivals=[], stamps=[];
  for(let i=0;i<5;i++){
    const [dest,stamp]=edges[dock][choices%3];
    choices=Math.floor(choices/3);
    dock=Number(dest);arrivals.push(dock);stamps.push(stamp);
  }
  routes.push({arrivals,stamps,dock});
}
assert.equal(new Set(routes.map(r=>r.arrivals.join(""))).size,243);
const score=(r, circles, distinct, excluded)=>[
  r.stamps.filter(s=>s==="C").length===circles,
  new Set(r.arrivals).size===distinct,
  !r.arrivals.includes(excluded)
];
const matches=(...params)=>routes.filter(r=>score(r,...params).every(Boolean));
const primary=matches(3,5,4), extra=matches(1,3,1);
const codes=xs=>xs.map(r=>r.arrivals.join("")).sort();
assert.deepEqual(codes(primary),["10352"]);
assert.deepEqual(codes(extra),["24024","24524","25454","35454"]);
assert.deepEqual([...new Set(extra.map(r=>r.dock))],[4]);
const omissions=Array.from({length:8},(_,mask)=>{
  const kept=routes.filter(r=>score(r,3,5,4).every((yes,i)=>yes||!(mask>>i&1)));
  return [kept.length,new Set(kept.map(r=>r.dock)).size];
});
assert.deepEqual(omissions,[[243,6],[40,6],[57,6],[11,5],[93,5],[9,3],[10,5],[1,1]]);
console.log("Original: one route and one dock. Bonus: four routes, one dock.");
