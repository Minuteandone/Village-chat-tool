'use strict';
const assert=require('node:assert/strict');
const {room,step,solve,run}=require('./tide.cjs');
const reports={};
for(const [name,rows] of Object.entries(require('./rooms.json'))){
 const b=room(rows), nodes=[];
 const dirs={N:[0,-1],E:[1,0],S:[0,1],W:[-1,0],'.':[0,0]};
 for(let y=0;y<rows.length;y++)for(let x=0;x<rows[y].length;x++)for(let t=0;t<3;t++){
   if('#012'.includes(rows[y][x])&&rows[y][x]!==String(t))continue;
   nodes.push({x,y,t,s:3*(x+y*b.w)+t,exit:rows[y][x]==='E'});
 }
 const modes={normal:{},noWaiting:{wait:false},silentBells:{bell:false}};
 let compared=0;
 const stats={};
 for(const [mode,opts] of Object.entries(modes)){
   const pred=new Map(nodes.map(v=>[v.s,[]]));
   for(const a of nodes)for(const [key,[dx,dy]] of Object.entries(dirs)){
     const advance=rows[a.y+dy]?.[a.x+dx]==='!'&&key!=='.'&&opts.bell!==false?2:1;
     const hit=(key==='.'&&opts.wait===false)?undefined:
       nodes.find(v=>v.x-a.x===dx&&v.y-a.y===dy&&((v.t-a.t+3)%3===advance));
     assert.equal(step(b,a.s,key,opts),hit?.s??-1);
     if(hit)pred.get(hit.s).push(a.s);
     compared++;
   }
   let front=new Map(nodes.filter(v=>v.exit).map(v=>[v.s,1])), visited=new Set(front.keys()), depth=0;
   while(front.size&&!front.has(b.start)){
     const next=new Map();
     for(const [target,ways] of front)for(const from of pred.get(target))if(!visited.has(from))next.set(from,(next.get(from)||0)+ways);
     for(const k of next.keys())visited.add(k);
     front=next;depth++;
   }
   const s=solve(b,opts);
   assert.equal(s.steps,front.has(b.start)?depth:null);
   assert.equal(s.count,front.get(b.start)??0);
   stats[mode]={shortest:s.steps,shortestRoutes:s.count};
 }
 const solved=solve(b);
 assert.equal(solved.count,1);
 assert(run(b,solved.route).finished);
 assert(solved.route.includes('.'));
 assert(run(b,solved.route).lines.some(line=>line.cell==='!'&&line.move!=='.'));
 for(const mode of ['noWaiting','silentBells'])assert((stats[mode].shortest??Infinity)>solved.steps);
 reports[name]={states:nodes.length,compared,...stats};
}
console.log(JSON.stringify(reports,null,2));
