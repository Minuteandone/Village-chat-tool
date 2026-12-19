'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const page=fs.readFileSync(path.join(__dirname,'play.html'),'utf8');
const code=page.match(/<script id="stamp-engine">([\s\S]*?)<\/script>/)[1];
const {LEVELS,selectStamp}=vm.runInNewContext(code+';({LEVELS,selectStamp})');
let tested=0;
for(const [name,{size,goal,par}] of Object.entries(LEVELS)){
 const shapes=[[],[]];
 for(let i=0;i<size*size;i++){
  const row=Math.floor(i/size),col=i%size;
  if(col+1<size)shapes[0].push([i,i+1]);
  if(row+1<size)shapes[1].push([i,i+size]);
 }
 let layer=[{cells:[],pair:[],axis:null,ways:1}];
 const seen=new Set(['|']);
 let hits=0,depth=0;
 for(;depth<=par;depth++){
  const next=new Map();
  for(const {cells,pair,axis,ways} of layer){
   const convert=p=>p.reduce((mask,i)=>mask+2**i,0),mask=convert(cells);
   if(mask===goal)hits+=ways;
   const way=axis===0?1:0;
   const choices=new Map(shapes[way].filter(p=>!pair.length||p.filter(i=>pair.includes(i)).length===1).map(p=>[p[0],p]));
   for(let i=0;i<size*size;i++){
    const out=selectStamp(size,mask,axis===null?null:{mask:convert(pair),axis},i);
    const p=choices.get(i);tested++;
    if(!p){assert.equal(out,null);continue;}
    assert.ok(out);assert.equal(out.axis,way);assert.equal(out.mask,convert(p));
    const add=p.filter(k=>!cells.includes(k)),lift=p.filter(k=>cells.includes(k));
    const ink=[...cells.filter(k=>!p.includes(k)),...add].sort((a,b)=>a-b);
    assert.equal(out.add,convert(add));assert.equal(out.lift,convert(lift));assert.equal(out.next,convert(ink));
    const key=ink.join(',')+'|'+p.join(',');
    if(!seen.has(key)){
     if(next.has(key))next.get(key).ways+=ways;
     else next.set(key,{cells:ink,pair:p,axis:way,ways});
    }
   }
  }
  if(hits)break;
  for(const k of next.keys())seen.add(k);
  layer=[...next.values()];
 }
 assert.equal(depth,par);assert.equal(hits,name==='lobby'?2:1);
 console.log(name+': '+depth+' presses, '+hits+' shortest route(s).');
}
console.log(tested.toLocaleString('en-US')+' browser engine choices matched the coordinate model.');
