'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {room,step,actions,solve}=require('./tide.cjs');
const json={};
for(const [key,rows] of Object.entries(require('./rooms.json'))){
 const b=room(rows),next=[];
 for(let s=0;s<3*b.n;s++){
   const c=b.cells[Math.floor(s/3)], playable=c!=='#'&&(!'012'.includes(c)||Number(c)===s%3);
   next.push(actions.map(([a])=>!playable?-1:step(b,s,a)));
 }
 json[key]={...b,next};
}
const path=__dirname+'/play.html';
const output=fs.readFileSync(__dirname+'/board.template','utf8').replace('__ROOMS__',JSON.stringify(json));
if(process.argv.includes('--check')){
 assert.equal(output,fs.readFileSync(path,'utf8'));
 let transitions=0;
 const exported=JSON.parse(output.match(/id="rooms">([^<]*)/)[1]);
 for(const [key,b] of Object.entries(exported)){
  const q=[b.start],seen=new Set(q);
  for(const s of q)for(const [i,[a]] of actions.entries()){
   const target=b.next[s][i];assert.equal(target,step(b,s,a)); transitions++;
   if(target>=0&&!seen.has(target)){q.push(target);seen.add(target);}
  }
  let s=b.start;for(const a of solve(b).route)s=b.next[s][actions.findIndex(([k])=>k===a)];
  assert.equal(Math.floor(s/3),b.end);
 }
 console.log(transitions+' reachable browser table moves agree with the terminal rules.');
}else fs.writeFileSync(path,output);
