'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(require('node:path').join(__dirname,'scan.html'),'utf8');
assert.doesNotMatch(html,/<(?:script|link)[^>]+(?:src|href)=/i);
const script=html.match(/<script>([\s\S]+)<\/script>/)[1];

class El {
 constructor(){this.events={};this.children=[];this.attrs={};this.value='0';}
 addEventListener(k,f){this.events[k]=f;}
 append(e){this.children.push(e);}
 replaceChildren(){this.children=[];}
 setAttribute(k,v){this.attrs[k]=v;}
 click(){if(!this.disabled)this.events.click();}
}
const els=Object.fromEntries(['demo','picture','note','meter','prev','next','reset','end','marks'].map(k=>[k,new El()]));
const document={getElementById:k=>els[k],createElementNS:()=>new El()};
vm.runInNewContext(script,{document});
const {demo,picture,note,meter,next,prev,reset,end,marks}=els;
const expected=[
 [[0,1,2,5,8,7]],
 [[0,4,8,9,10,6,2,3]],
 [[0,1,2,3],[8,9,13,12,8]],
 [[0,1,2,3],[5,6,7],[5,9,13]]
];
function edges(paths,n){
 return paths.flatMap(p=>p.slice(1).map((j,k)=>[p[k],j].sort((a,b)=>a-b).join(':'))).sort();
}
function visible(n){
 return picture.children.filter(e=>'x1'in e.attrs).map(e=>{
  const {x1,y1,x2,y2}=e.attrs;
  return [(y1-.5)*n+x1-.5,(y2-.5)*n+x2-.5].join(':');
 }).sort();
}
let states=0;
const results=[/^One connected/,/^One connected/,/disconnected loop/,/^No route/];
for(let c=0;c<4;c++){
 demo.value=''+c;demo.events.change();
 const n=c===0?3:4,limit=2*n+2, prefix=[];
 assert.match(marks.textContent,/S: R1 C1/);
 assert.equal(prev.disabled,true);
 for(let s=0;s<=limit;s++){
   assert.equal(meter.textContent,'Step '+s+' of '+limit);
   if(s===1)assert.match(note.textContent,c===0?/separate rows/:/share a row/);
   if(s>=2&&s<limit){
     const k=s-2,axis=k<n?0:1,line=k%n, step=axis===0?1:n;
     prefix.push(...edges(expected[c],n).filter(key=>{
       const [a,b]=key.split(':').map(Number);
       return b-a===step&&(axis===0?Math.floor(a/n):a%n)===line;
     }));
   }
   if(c===3&&s===3)assert.match(note.textContent,/still down at the edge/);
   assert.deepEqual(visible(n),[...prefix].sort());
   states++;next.click();
 }
 assert.match(note.textContent,results[c]);assert.equal(next.disabled,true);
 prev.click();assert.equal(next.disabled,false);
 reset.click();assert.equal(meter.textContent,'Step 0 of '+limit);
 end.click();assert.match(note.textContent,results[c]);
}
console.log(states+' scan views and all result, back, reset, and change controls matched.');
