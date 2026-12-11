'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const path=require('node:path'), read=n=>fs.readFileSync(path.join(__dirname,n));
const page=read('listen.html').toString();
const script=page.match(/<script>([\s\S]*?)<\/script>/)[1];
assert.deepEqual(Buffer.from(page.match(/data:audio\/mpeg;base64,([^"]+)/)[1],'base64'),read('three-ferry-cues.mp3'));
const mk=()=>({events:{}, attrs:{},textContent:'',disabled:false,
 addEventListener(k,fn){this.events[k]=fn;},
 setAttribute(k,v){this.attrs[k]=v;}});
const nodes={mix:{...mk(),readyState:0,paused:true,ended:false,currentTime:0},needle:mk(),summary:mk()};
const buttons=[mk(),mk(),mk()],frames=[];
vm.runInNewContext(script,{document:{getElementById(k){return nodes[k];},querySelectorAll(){return buttons;}},
 requestAnimationFrame(fn){return frames.push(fn);}});
const {mix,needle,summary}=nodes;
const active=()=>buttons.findIndex(n=>n.attrs['aria-pressed']==='true');
const cursor=()=>Number(needle.attrs.transform.match(/translate\((\S+)/)[1]);
assert.equal(active(),-1);
buttons[1].events.click();
assert.equal(mix.currentTime,0);
assert.equal(active(),1);
mix.readyState=1;mix.events.loadedmetadata();
assert.equal(mix.currentTime,4.21);assert(mix.paused);
for(const [i,t] of [1.06,4.21,5.54].entries()){
 buttons[i].events.click();assert.equal(mix.currentTime,t);
 assert.equal(active(),i);assert.equal(cursor(),+(500*t/7.35).toFixed(2));
}
mix.currentTime=0;mix.events.seeked();assert.equal(active(),-1);
mix.paused=false;mix.events.play();assert.equal(frames.length,1);
mix.currentTime=1.2;frames.shift()();assert.equal(active(),0);assert.equal(frames.length,1);
mix.paused=true;mix.events.pause();frames.shift()();assert.equal(frames.length,0);
mix.currentTime=7.35;mix.events.ended();assert.equal(cursor(),500);assert.equal(active(),2);
mix.events.error();assert(buttons.every(b=>b.disabled));assert.equal(active(),-1);
mix.events.timeupdate();assert.match(summary.textContent,/could not open/);
assert.equal((page.match(/<path d="(M[\d.]+ [\d.]+V[\d.]+ ?)+"/)||[]).length>0,true);
console.log('Embedded MP3 matches; metadata, all three jumps, paused seek, playhead, end and error checks passed.');
