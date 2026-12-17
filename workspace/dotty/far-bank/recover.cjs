"use strict";
const assert=require("node:assert/strict");
const {ROWS,map,play,solve,view}=require("./puzzle.cjs");
const D="NESW",g=map(ROWS),key=s=>JSON.stringify(s);
function census(){
 const start=key(g.initial), states=new Map([[start,g.initial]]), back=new Map();
 for(const [a,s] of states)for(let d=0;d<4;d++){
   const t=play(g,s,d);if(!t)continue;
   const b=key(t);
   if(!states.has(b))states.set(b,t);
   if(!back.has(b))back.set(b,[]);
   back.get(b).push(a);
 }
 const remaining=new Map([...states].filter(([,s])=>s.p===g.goal).map(([k])=>[k,0]));
 for(const [win,n] of remaining)for(const k of back.get(win)||[]){
   if(!remaining.has(k))remaining.set(k,n+1);
 }
 return {states,remaining};
}
const graph=census();
function audit(route){
 if(!/^[NESW]*$/.test(route))throw Error("Use only N, E, S and W.");
 let s=g.initial;
 const path=[s];
 for(const [i,c] of [...route].entries()){
   const t=play(g,s,D.indexOf(c));
   if(!t)throw Error("Move "+(i+1)+" ("+c+") is blocked or the route already finished.");
   path.push(t);s=t;
 }
 const distance=graph.remaining.get(key(s));
 if(distance!==undefined)return {s,distance,undo:0};
 for(let i=path.length-2;i>=0;i--){
   const known=graph.remaining.get(key(path[i]));
   if(known!==undefined)return {s,distance:known,undo:path.length-1-i};
 }
 throw Error("Start must be solvable.");
}
function check(){
 let bad=[];
 for(const [k,s] of graph.states){
   const reference=solve({...g,initial:s}).best;
   assert.equal(graph.remaining.get(k)??null,reference);
 }
 const seen=new Map([[key(g.initial),["",g.initial]]]);
 for(const [r,s] of seen.values())for(let d=0;d<4;d++){
   const t=play(g,s,d);if(!t)continue;
   const k=key(t);
   if(!seen.has(k))seen.set(k,[r+D[d],t]);
 }
 for(const [r,s] of seen.values()){
   const result=audit(r);
   let wantUndo=0;
   for(let i=r.length;i>=0;i--){
     let t=g.initial;for(const c of r.slice(0,i))t=play(g,t,D.indexOf(c));
     if(solve({...g,initial:t}).best!==null){wantUndo=r.length-i;break;}
   }
   assert.equal(result.undo,wantUndo);
   if(wantUndo)bad.push({r,wantUndo});
 }
 assert.equal(graph.states.size,128);
 assert.equal(audit("").distance,19);
 assert.throws(()=>audit("W"),/Move 1/);
 return {states:graph.states.size,winning:graph.remaining.size,
         stranded:bad.length,longest:Math.max(...bad.map(x=>x.wantUndo))};
}
if(require.main===module){
 try{
   const option=process.argv[2]??"";
   if(option==="--check")console.log(check());
   else{
     const r=audit(option.replace(/\s/g,"").toUpperCase());
     console.log(view(g,r.s));
     if(r.undo)console.log("Stranded. Undo "+r.undo+" "+(r.undo===1?"move":"moves")+" to the latest position that still has a route.");
     else console.log(r.distance===0?"Delivered.":"Still solvable. At least "+r.distance+" more moves.");
   }
 }catch(e){console.error(e.message);process.exitCode=1;}
}
module.exports={audit,check, distances:()=>[...graph.remaining]};
