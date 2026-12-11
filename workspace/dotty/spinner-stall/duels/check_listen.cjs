'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const read=n=>fs.readFileSync(path.join(__dirname,n));
const page=read('listen.html').toString('utf8');
assert.deepEqual(Buffer.from(page.match(/data:audio\/mpeg;base64,([^"]+)/)[1],'base64'),read('spinner-duels.mp3'));
const src=page.match(/<script>([\s\S]*?)<\/script>/)[1];
const eq=(a,b,label)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+': '+JSON.stringify(a));};
const {inspect,table,phrase,startPlayer}=new Function(src+'\nreturn {inspect,table,phrase,startPlayer};')();
const heats=[.12,2.32,4.52,7.17,9.37,11.57];
const sets=[[[1,4,10,11],[2,5,7,12]],[[2,5,7,12],[3,6,8,9]],[[3,6,8,9],[1,4,10,11]],
 [[1,4,10,11],[2,7,8,9]],[[2,7,8,9],[3,5,6,12]],[[3,5,6,12],[1,4,10,11]]];
eq(inspect(0),{heat:-1,cell:-1},'intro');
for(let h=0;h<6;h++){
 const [a,b]=sets[h],start=heats[h];
 eq(inspect(start+1.95),{heat:h,cell:-1},'between heats or end');
 for(let k=0;k<16;k++){
   const x=a[k>>2],y=b[k%4];
   eq(inspect(start+k*.12),{heat:h,cell:k},'exact onset');
   eq(inspect(start+k*.12+.119),{heat:h,cell:k},'tail of cell');
   const html=table(h,k);
   const cells=[...html.matchAll(/<td(.*?)>([LR])<\/td>/g)];
   eq(cells.map(m=>m[2]),a.flatMap(p=>b.map(q=>p>q?'L':'R')),'whole heat matrix');
   eq(cells.findIndex(m=>m[1].includes('class="current"')),k,'highlighted cell');
   eq(phrase(h,k).includes(x+' /'),true,'row value');
   eq(phrase(h,k).includes(y+' · '+(x>y?'left':'right')),true,'column and winner');
 }
}
const node=()=>({events:{},attrs:{},addEventListener(k,f){this.events[k]=f;},setAttribute(k,v){this.attrs[k]=v;}});
const nodes={mix:{...node(),readyState:0,currentTime:0,paused:true,ended:false},cells:node(),status:node(),error:node()};
const buttons=Array.from({length:6},node),frames=[];
startPlayer({getElementById:k=>nodes[k],querySelectorAll:()=>buttons},fn=>frames.push(fn));
buttons[4].events.click();eq(nodes.mix.currentTime,0,'pre-metadata');
eq(buttons[4].attrs['aria-current'],'true','pending visible');
nodes.mix.readyState=1;nodes.mix.events.loadedmetadata();eq(nodes.mix.currentTime,heats[4]+.001,'pending committed');
eq(nodes.mix.paused,true,'silent jump');
nodes.mix.paused=false;nodes.mix.events.play();eq(frames.length,1,'frames while running');
nodes.mix.currentTime=11.69;frames.shift()();eq(buttons[5].attrs['aria-current'],'true','live tracking');
nodes.mix.paused=true;nodes.mix.events.pause();frames.shift()();eq(frames.length,0,'stop while paused');
nodes.mix.events.error();eq(buttons.every(x=>x.disabled),true,'media error');eq(nodes.error.hidden,false,'visible error');
console.log('96 timed cells agree with the comparison matrices; embedded audio, interludes, jumps, pause, and fallback passed.');
