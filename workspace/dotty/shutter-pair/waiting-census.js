"use strict";
// Run: node waiting-census.js. Six windows in each row, three shutter phases.
const width=6, phaseSize=36, count=108;
const id=(a,b,p)=>a*6+b+p*phaseSize;
const decode=i=>[Math.floor((i%phaseSize)/6),i%6,Math.floor(i/phaseSize)];
const cases=Array.from({length:125},(_,i)=>[Math.floor(i/25),Math.floor(i/5)%5,i%5]);

function graph(gates, commands){
  return Array.from({length:count},(_,i)=>{
    const [a,b,p]=decode(i), gap=gates[p];
    const walk=(from,d)=>{
      const to=from+d;
      return to<0||to>=width||(d!==0&&Math.min(from,to)===gap)?from:to;
    };
    return commands.map(c=>{
      const d={L:-1,R:1,W:0}[c];
      return id(walk(a,d),walk(b,-d),(p+1)%3);
    });
  });
}
function shortest(edges, seeds){
  const distance=Array(count).fill(-1), queue=[...seeds];
  for(const seed of seeds)distance[seed]=0;
  for(const v of queue)for(const w of edges[v]){
    if(distance[w]>=0)continue;
    distance[w]=1+distance[v];queue.push(w);
  }
  return distance;
}
function reverse(gates, waiting){
  // Independent gate test: a right move fails at the left window of the
  // shutter, a left move fails at the right window.
  const edges=Array.from({length:count},()=>[]);
  for(let phase=0;phase<3;phase++)for(let a=0;a<6;a++)for(let b=0;b<6;b++){
    const gate=gates[phase];
    const left=x=>x===0||x===gate+1?x:x-1;
    const right=x=>x===5||x===gate?x:x+1;
    const next=(phase+1)%3, from=id(a,b,phase);
    edges[id(left(a),right(b),next)].push(from);
    edges[id(right(a),left(b),next)].push(from);
    if(waiting)edges[id(a,b,next)].push(from);
  }
  return edges;
}
const totals={same:0,unreachable:0,fasterWithWait:0,waitRequired:0}, savings={};
for(const gates of cases){
  const f=[graph(gates,["L","R","W"]),graph(gates,["L","R"])];
  const back=[reverse(gates,true),reverse(gates,false)];
  const matrices=f.map((out,k)=>{
    const distances=Array.from({length:phaseSize},(_,start)=>shortest(out,[start]));
    const matrix=distances.map(row=>Array.from({length:phaseSize},(_,target)=>{
      const scores=[row[target],row[target+36],row[target+72]].filter(v=>v>=0);
      return scores.length?Math.min(...scores):-1;
    }));
    for(let j=0;j<phaseSize;j++){
      const backward=shortest(back[k],[j,j+36,j+72]);
      for(let i=0;i<phaseSize;i++)if(matrix[i][j]!==backward[i])throw Error("Distance mismatch");
    }
    return matrix;
  });
  for(let i=0;i<phaseSize;i++)for(let j=0;j<phaseSize;j++){
    const w=matrices[0][i][j], nw=matrices[1][i][j];
    if(w<0){if(nw>=0)throw Error("No-wait route missing from full graph");totals.unreachable++;}
    else if(nw<0)totals.waitRequired++;
    else if(w===nw)totals.same++;
    else {if(w>nw)throw Error("Wait increased the minimum");totals.fasterWithWait++;savings[nw-w]=(savings[nw-w]??0)+1;}
  }
}
const maxSaved=Math.max(...Object.keys(savings).map(Number));
if(maxSaved!==6||totals.waitRequired!==3692||savings[6]!==152)throw Error("Unexpected result");

const witnesses=[
  {gates:[0,1,2],start:[1,4],goal:[2,2],withWait:"WRWR",withoutWait:"LLLRRLRLRR"},
  {gates:[0,0,3],start:[3,5],goal:[4,5],withWait:"RWL",withoutWait:null},
];
for(const example of witnesses)for(const waiting of [true,false]){
  const {gates,start,goal}=example, word=waiting?example.withWait:example.withoutWait;
  const commands=waiting?["L","R","W"]:["L","R"];
  const edges=graph(gates,commands), from=id(...start,0);
  const distances=shortest(edges,[from]);
  const valid=[0,1,2].map(p=>distances[id(...goal,p)]).filter(d=>d>=0);
  if(word===null){if(valid.length)throw Error("No-wait witness is reachable");continue;}
  let at=from;
  for(const c of word)at=edges[at][commands.indexOf(c)];
  if(at%phaseSize!==id(...goal,0)||word.length!==Math.min(...valid))throw Error("Witness mismatch");
}
console.log(JSON.stringify({cases:125*phaseSize*phaseSize,totals,savings,maxSaved,witnesses},null,2));
