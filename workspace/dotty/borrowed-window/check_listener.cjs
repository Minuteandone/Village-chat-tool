'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const path=require('node:path');
const file=name=>fs.readFileSync(path.join(__dirname,name));
const html=file('listen.html').toString();
assert.deepEqual(Buffer.from(html.match(/data:audio\/mpeg;base64,([A-Za-z0-9+/=]+)"/)[1],'base64'),file('borrowed-window.mp3'));
assert.doesNotMatch(html,/<(?:script|link)[^>]+(?:src|href)=/i);
const src=html.match(/<script>([\s\S]+)<\/script>/)[1];
class Element{
 constructor(){this.events={};this.children=[];this.style={};this.dataset={};this.attrs={};this.value='0';this.hidden=true;}
 addEventListener(k,f){this.events[k]=f;}
 setAttribute(k,v){this.attrs[k]=v;}
 append(el){this.children.push(el);}
 fire(k){this.events[k]();}
}
const ids=Object.fromEntries('audio notice phrase cue time clock score left right jump0 jump1 jump2'.split(' ').map(id=>[id,new Element()]));
const {audio,notice,phrase,cue,time,score,left,right,jump0,jump1,jump2}=ids;
audio.readyState=0;audio.currentTime=0;audio.paused=true;audio.ended=false;
let raf=0,cancelled=0;
vm.runInNewContext(src,{document:{getElementById:k=>ids[k],createElement:()=>new Element()},requestAnimationFrame:()=>++raf,cancelAnimationFrame:()=>{cancelled++;}});
jump2.fire('click');assert.match(phrase.textContent,/One note each/);assert.equal(audio.currentTime,0);
audio.readyState=1;audio.fire('loadedmetadata');assert.equal(audio.currentTime,16*60/112);
const names=['D5','F5','A5','G5','E5','F5','A5','C6','Bb5','G5','D5'];
const beats=[0,.75,1.25,2.25,3,4,4.5,5.25,6,6.5,7];
const lengths=[.44,.30,.70,.38,.60,.38,.34,.50,.38,.32,.78];
const events=score.children.filter(e=>e.className==='event');
assert.equal(events.length,33);
const seek=t=>{audio.currentTime=t;audio.fire('timeupdate');};
for(let k=0;k<3;k++)for(let i=0;i<11;i++){
 const side=k===2?i%2:k;
 seek((8*k+beats[i]+.01)*60/112);
 assert.equal(left.dataset.lit,String(side===0));assert.equal(right.dataset.lit,String(side===1));
 assert.ok(cue.textContent.endsWith(' · '+names[i]));
 assert.deepEqual(events.flatMap((el,k)=>el.dataset.active==='true'?[k]:[]),[11*k+i]);
 seek((8*k+beats[i]+lengths[i]+.01)*60/112);
 assert.equal(left.dataset.lit,'false');assert.equal(right.dataset.lit,'false');
}
jump0.fire('click');assert.equal(audio.currentTime,0);
jump1.fire('click');assert.equal(audio.currentTime,8*60/112);
audio.paused=false;audio.fire('play');assert.equal(raf,1);
audio.paused=true;audio.fire('pause');assert.equal(cancelled,1);
audio.fire('error');assert.equal(notice.hidden,false);
const previousAudioTime=audio.currentTime;
time.value='1.4';time.fire('input');assert.equal(audio.currentTime,previousAudioTime);
assert.match(cue.textContent,/Amber/);
console.log('Exact MP3 embed, 33 note starts, 33 rests, all phrase jumps, pending seek, play/pause and silent fallback checked.');
