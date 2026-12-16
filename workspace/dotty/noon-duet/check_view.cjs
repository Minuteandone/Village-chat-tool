const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const html=fs.readFileSync('listen.html','utf8');
const block=id=>html.match(new RegExp('<script [^>]*id="'+id+'">([\\s\\S]*?)</script>'))[1];
const data=JSON.parse(block('score'));
for(const [id,file] of [['solo-clay','clay'],['solo-reed','reed']]){
  assert.deepEqual(Buffer.from(JSON.parse(block(id)),'base64'),fs.readFileSync(file+'.mp3'));
}
const mix=html.match(/id="player" [^>]*src="(data:audio\/mpeg;base64,[^"]+)"/)[1];
assert.deepEqual(Buffer.from(mix.split(',')[1],'base64'),fs.readFileSync('noon.mp3'));
const els={};
const get=id=>els[id]??={textContent:'',innerHTML:'',attributes:{},events:{},value:17,
  setAttribute(k,v){this.attributes[k]=v;},getAttribute(k){return this.attributes[k];},
  addEventListener(k,f){this.events[k]=f;},event(k){this.events[k]();}};
const p=get('player'); p.attributes.src=mix;p.currentSrc=mix;p.currentTime=0;p.duration=11.22;
let pauses=0;p.pause=()=>{pauses++;};
for(const id of ['score','solo-clay','solo-reed'])get(id).textContent=block(id);
const controls={'mix':'click','clay':'click','reed':'click','fold':'click','tick':'input','cue-clay':'click','cue-reed':'click'};
assert.match(html,/<p id="score-status" role="status">Loading the score and solo tracks…<\/p>/);
assert.doesNotMatch(html.match(/<audio [^>]*>/)[0],/\bautoplay\b/);
for(const [id,event] of Object.entries(controls)){
  assert.match(html,new RegExp('<(?:button|input) id="'+id+'" disabled(?: |>)'));
  Object.defineProperty(get(id),'disabled',{
    get(){return true;},configurable:true,
    set(value){
      assert.equal(value,false);
      assert.equal(typeof this.events[event],'function');
      assert.match(get('roll').innerHTML,/NOON/);
      Object.defineProperty(this,'disabled',{value,writable:true});
    }
  });
}
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document:{getElementById:get}});
for(const id of Object.keys(controls))assert.equal(get(id).disabled,false);
assert.equal(get('score-status').textContent,'Score and solo tracks ready.');
assert.equal(pauses,0);
const expanded=Object.fromEntries(Object.entries(data.voices).map(([key,a])=>{
  const row=Array(36).fill('rest');for(const [s,d,n] of a)for(let j=s;j<s+d;j++) row[j]=n;
  return [key,row];
}));
for(const fold of [false,true]){
  if(fold)get('fold').event('click');
  for(let t=0;t<36;t++){
    get('tick').value=t;get('tick').event('input');
    const r=fold?35-t:t;
    assert.match(get('readout').textContent,new RegExp(`Clay, tick ${t+1}: ${expanded.Clay[t]}\\. Reed, tick ${r+1}: ${expanded.Reed[r]}\\.`));
  }
  assert.match(get('roll').innerHTML,/NOON/);
  const coordinates=kind=>[...get('roll').innerHTML.matchAll(new RegExp(`class="${kind}" data-start="([^"]*)" data-width="([^"]*)" data-pitch="([^"]*)"`,'g'))].map(m=>m.slice(1).join(':')).sort();
  assert.equal(coordinates('clay').length,17);
  assert.equal(coordinates('reed').length,17);
  if(fold)assert.deepEqual(coordinates('clay'),coordinates('reed'));
  else assert.notDeepEqual(coordinates('clay'),coordinates('reed'));
}
p.currentTime=5.1;
get('clay').event('click');
const oldSrc=p.src;
p.currentTime=0;
get('reed').event('click');
p.currentSrc=oldSrc;p.event('loadedmetadata');assert.equal(p.currentTime,0);
p.currentSrc=p.src;p.event('loadedmetadata');assert.equal(p.currentTime,5.1);
assert.equal(get('reed').attributes['aria-pressed'],'true');
get('mix').event('click');
p.currentSrc=p.src;p.event('loadedmetadata');assert.equal(p.currentTime,5.1);assert.equal(pauses,3);
assert.equal(p.currentSrc,mix);
p.event('error');assert.match(get('playing').textContent,/could not open/);
console.log('Noon folding score: 72 readings, identical folded geometry, three exact embedded mixes, source switching and stale metadata checked.');

// Sweep all milliseconds through the written span and decay, in both modes.
let checked=0;
for(const fold of [true,false]){
  if(!fold)get('fold').event('click');
  // Use the actual initialized controls (no user-facing timer).
  for(let ms=0;ms<=11220;ms++){
    p.currentTime=ms/1000;p.event('timeupdate');
    const a=get('live-clay').attributes,b=get('live-reed').attributes;
    if(ms>=10800){
      assert.equal(a.visibility,'hidden');assert.equal(b.visibility,'hidden');
    }else{
      assert.equal(a.visibility,'visible');assert.equal(b.visibility,'visible');
      const forward=38+ms/30,reverse=398-ms/30;
      assert(Math.abs(Number(a.x1)-forward)<1e-10);
      assert(Math.abs(Number(b.x1)-(fold?reverse:forward))<1e-10);
    }
    assert.equal(get('tick').value,35);
    checked++;
  }
  for(let t=0;t<36;t++){
    get('tick').value=t;get('tick').event('input');
    get('cue-clay').event('click');assert(Math.abs(p.currentTime-.3*t)<1e-10);
    get('cue-reed').event('click');assert(Math.abs(p.currentTime-.3*(fold?35-t:t))<1e-10);
    assert.equal(get('tick').value,t);
  }
}
get('clay').event('click');
get('tick').value=0;get('tick').event('input');
get('cue-clay').event('click');
p.currentSrc=p.src;p.event('loadedmetadata');
assert.equal(p.currentTime,0);
console.log(`Noon: ${checked} playback samples, 144 cues, stationary inspector and queued zero cue checked.`);
