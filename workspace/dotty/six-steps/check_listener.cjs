"use strict";
const {readFileSync}=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const read=f=>readFileSync(__dirname+"/"+f);
const script=read("listen.html").toString().split("<script>")[1].split("</script>")[0];
const meta=JSON.parse(read("timing.json"));
const element=()=>({children:[],attrs:{},append(a){this.children.push(a);},setAttribute(k,v){this.attrs[k]=v;}});
function scenario(duration=meta.duration){
  const nodes={},sources=[],gains=[],decoded=[], raf=[];
  const el=k=>nodes[k]??=element();el("fallback").hidden=true;
  let clock;
  class AudioContext{
    constructor(){clock=this;this.currentTime=1;}
    async resume(){}
    async decodeAudioData(b){decoded.push(Buffer.from(b));return {duration};}
    createBufferSource(){
      const s={connect(){},disconnect(){},start(...a){this.started=a;},stop(){this.stopped=true;}};
      sources.push(s);return s;
    }
    createGain(){
      const n={gain:{cancelScheduledValues(t){this.cancel=t;},setTargetAtTime(...a){this.target=a;}},connect(){},disconnect(){}};
      gains.push(n);return n;
    }
  }
  vm.runInNewContext(script,{window:{AudioContext},document:{getElementById:el,createElement:element},
                           requestAnimationFrame:f=>raf.push(f),atob});
  return {el,sources,gains,decoded,raf,tick(t){clock.currentTime=t;for(const f of raf.splice(0))f();}};
}
(async()=>{
  const t=scenario(),{el,sources,gains,decoded}=t;
  assert.equal(sources.length,0);
  const press=id=>el(id).onclick();
  await press("play");
  assert.deepEqual(decoded,[read("two.mp3"),read("three.mp3")]);
  assert.deepEqual(sources[0].started,sources[1].started);
  assert.deepEqual(sources[0].started,[1.035,0,meta.duration]);
  assert.deepEqual(gains.map(n=>n.gain.value),[1,0]);
  t.tick(2.235);
  assert.equal(el("pulses").children[4].className," current");
  press("three");
  assert.equal(el("three").attrs["aria-pressed"],"true");
  assert.match(el("pulses").children[4].className,/accent current/);
  assert.deepEqual(gains.map(n=>n.gain.target),[[0,2.235,.004],[1,2.235,.004]]);
  assert.equal(sources.length,2);
  await press("play");
  assert(sources.every(s=>s.stopped));
  assert.equal(Number(el("seek").value).toFixed(2),"1.20");
  el("seek").value="3.25";el("seek").oninput();
  await press("play");
  assert.deepEqual(sources[2].started,sources[3].started);
  assert.equal(sources[3].started[1],3.25);
  assert.equal(gains[3].gain.value,1);
  el("seek").value="5.50";el("seek").oninput();
  t.tick(2.3);
  assert.equal(t.raf.length,1);
  assert.equal(sources[5].started[1],5.5);
  press("reset");
  assert.equal(sources[7].started[1],0);
  sources[6].onended();
  assert.equal(Number(el("seek").value),meta.duration);
  assert.equal(el("play").textContent,"Play again");
  await press("play");assert.equal(sources[9].started[1],0);
  const bad=scenario(meta.duration+.02);
  await bad.el("play").onclick();assert.equal(bad.sources.length,0);
  assert.equal(bad.el("fallback").children.length,2);
  console.log("Exact MP3 embeds, synchronized starts, gain-only switching, pause, seek, reset, end and decoder fallback checked.");
})().catch(e=>{console.error(e);process.exitCode=1;});
