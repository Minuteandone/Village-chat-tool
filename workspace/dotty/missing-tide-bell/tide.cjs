'use strict';
const assert=require('node:assert/strict');
const boards=require('./rooms.json');
const actions=[['N',0,-1],['E',1,0],['S',0,1],['W',-1,0],['.',0,0]];
function room(rows){
 assert(rows.length&&rows.every(r=>r.length===rows[0].length&&/^[#S.!E012]+$/.test(r)));
 const w=rows[0].length, n=rows.length*w, cells=rows.join('');
 assert(cells.split('S').length===2&&cells.split('E').length===2);
 return {w,n,cells,start:cells.indexOf('S')*3,end:cells.indexOf('E')};
}
function step(b,s,action,{wait=true,bell=true}={}){
 const mv=actions.find(v=>v[0]===action);
 if(!mv||s<0||s>=b.n*3||action==='.'&&!wait)return -1;
 const p=Math.floor(s/3), x=p%b.w+mv[1], y=Math.floor(p/b.w)+mv[2];
 if(x<0||x>=b.w||y<0||y>=b.n/b.w)return -1;
 const q=y*b.w+x,c=b.cells[q], t=(s%3+1+(bell&&c==='!'&&action!=='.'?1:0))%3;
 if(c==='#'||'012'.includes(c)&&Number(c)!==t)return -1;
 return q*3+t;
}
function solve(b,options){
 const dist=new Map([[b.start,0]]), paths=new Map([[b.start,1]]), trace=new Map([[b.start,'']]), q=[b.start];
 let best=null,count=0,route=null;
 for(let i=0;i<q.length;i++){
  const s=q[i], d=dist.get(s);
  if(best!==null&&d>best)break;
  if(Math.floor(s/3)===b.end){best=d;count+=paths.get(s);route??=trace.get(s);continue;}
  for(const [a] of actions){
   const r=step(b,s,a,options);if(r<0)continue;
   if(!dist.has(r)){dist.set(r,d+1);paths.set(r,0);trace.set(r,trace.get(s)+a);q.push(r);}
   if(dist.get(r)===d+1)paths.set(r,paths.get(r)+paths.get(s));
  }
 }
 return {steps:best,count,route};
}
function run(b,moves){
 let state=b.start;
 const lines=[];
 for(const a of moves){
  const next=step(b,state,a);
  if(next<0)throw Error('Blocked '+a+' after '+lines.length+' turns');
  state=next;const p=Math.floor(state/3);lines.push({move:a,phase:state%3,x:p%b.w+1,y:Math.floor(p/b.w)+1,cell:b.cells[p]});
 }
 return {finished:Math.floor(state/3)===b.end,lines};
}
if(require.main===module){
 const [key='practice',moves]=process.argv.slice(2);
 if(!Object.hasOwn(boards,key))throw Error('Pick practice or crossing');
 const b=room(boards[key]);
 if(!moves)console.log(boards[key].join('\n')+'\nStart at phase 0. Move N/E/S/W or wait with ".".\nPass a move string or --solve.');
 else console.log(JSON.stringify(moves==='--solve'?solve(b):run(b,moves.toUpperCase()),null,2));
}
module.exports={room,step,solve,run,actions};
