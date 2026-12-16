const assert=require('node:assert/strict'),vm=require('node:vm');
const {readFileSync}=require('node:fs');
const file=readFileSync('listen.html','utf8');
const block=file.match(/<script type="application\/json" id="audio-bundle">([\s\S]*?)<\/script>/)[1];
const bundle=JSON.parse(block),ids=['two-groups','three-groups','intro','tune'];
for(const [name,uri] of Object.entries(bundle.sources)) assert.deepEqual(Buffer.from(uri.split(',')[1],'base64'),readFileSync(name+'.flac'));
for(const id of ids)assert(file.includes('id="'+id+'" aria-pressed="'+(['two-groups','intro'].includes(id))+'" disabled'));
assert.doesNotMatch(file.match(/<audio [^>]+>/)[0],/autoplay/);
const elements={};
const get=id=>elements[id]??={id,textContent:'',attributes:{},events:{},children:[],
 append(e){this.children.push(e);elements[e.id]=e;},
 addEventListener(k,f){this.events[k]=f;},setAttribute(k,v){this.attributes[k]=v;},
 classList:{add(v){this[v]=true;},remove(v){this[v]=false;}}};
get('audio-bundle').textContent=block;
const p=get('player');p.src='';p.duration=NaN;p.currentTime=0;p.pauses=0;
p.pause=()=>p.pauses++;
vm.runInNewContext(file.match(/<script>([\s\S]*?)<\/script>/)[1],{document:{getElementById:get,createElement:()=>get(Symbol())}});
for(const id of ids)assert(!get(id).disabled);
const click=id=>get(id).events.click();
const is=label=>assert.match(get('status').textContent,label);
assert.equal(p.src,bundle.sources['two-groups']);
click('tune');is(/3\.00 s/);
click('three-groups');assert.equal(p.src,bundle.sources['three-groups']);
p.duration=7.75;p.currentSrc=bundle.sources['two-groups'];p.events.loadedmetadata();assert.equal(p.currentTime,0);
p.currentSrc=p.src;p.events.loadedmetadata();assert.equal(p.currentTime,3);
click('intro');assert.equal(p.currentTime,0);
for(let ms=0;ms<=7750;ms++){
 p.currentTime=ms/1000;p.events.timeupdate();
 const pulse=Math.min(12,Math.floor(ms/250));
 for(const [name,row] of [['two-groups','pulses-two'],['three-groups','pulses-three']]){
  assert.deepEqual(get(row).children.flatMap((e,i)=>e.className.endsWith(' accent')?[i]:[]),bundle.accent_ticks[name]);
  assert.deepEqual(get(row).children.flatMap((e,i)=>e.classList.now?[i]:[]),pulse<12?[pulse]:[]);
 }
}
p.events.error();is(/could not play/);assert.equal(p.pauses,4);
console.log('Exact FLAC embeds, 7,751 cursor times, paired cues, stale metadata, and media fallback passed.');
