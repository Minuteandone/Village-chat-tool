import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import {evaluate,words} from "./train.mjs";
const read=n=>fs.readFileSync(new URL(n,import.meta.url),"utf8");
const html=read("graft.html"), report=JSON.parse(read("graft.json"));
const ids=[...html.matchAll(/ id="([^"]+)"/g)].map(x=>x[1]);
assert.equal(ids.length,new Set(ids).size);
const el=Object.fromEntries(ids.map(id=>[id,{attrs:{},dataset:{},value:id==="bits"?"00":"0",setAttribute(k,v){this.attrs[k]=v;},addEventListener(k,fn){this[k]=fn;},focus(){this.focused=true;}}]));
const context=vm.createContext({document:{getElementById:(id)=>el[id]}});
vm.runInContext(html.match(/<script>([\s\S]+)<\/script>/)[1],context);
const data=JSON.parse(vm.runInContext("JSON.stringify(model)",context));
const swap=vm.runInContext("swapped",context), predict=vm.runInContext("predict",context);
const buckets=Array.from({length:12},(_,i)=>words(i+1));
const identity=[0,1,2,3].map(i=>[i,1]);
let rows=0,cases=0,replays=0;
assert.match(el["raw-count"].textContent,/18\/30.*4,075/);
assert.match(el["aligned-count"].textContent,/30\/30.*8,160/);
assert(el["aligned-load"].disabled);
el["raw-load"].onclick();assert.equal(el.prefix.textContent,"00");assert.match(el["trace-status"].textContent,/Wrong.*raw/);
el.prev.onclick();assert.equal(el.prefix.textContent,"0");assert.equal(el["raw-pred"].dataset.bad,"false");
el.next.onclick();assert.equal(el["raw-pred"].dataset.bad,"true");
el.start.onclick();assert.equal(el["raw-pred"].textContent,"Waiting");
for(const [pi,p] of data.pairs.entries()){
  el.pair.value=String(pi);el.pair.onchange();
  for(let mask=0;mask<16;mask++){
    for(let i=0;i<4;i++){
      const current=el["u"+(i+1)].attrs["aria-pressed"]==="true";
      if(current!==Boolean(mask&(1<<i)))el["u"+(i+1)].onclick();
    }
    for(const [offset,mode,map] of [[0,"raw",identity],[16,"aligned",p.align]]){
      const r=report.pairs[pi].rows[offset+mask];
      const w=swap(data.weights[p.base],data.weights[p.donor],map,mask);
      const measured=buckets.map(b=>evaluate(w,b));
      assert.deepEqual(measured.map(a=>a.correct),r.byLength);
      assert.equal(measured.find(a=>a.firstFailure)?.firstFailure.bits??null,r.firstFailure);
      assert(el[mode+"-count"].textContent.startsWith(r.train+"/30"));
      assert(el[mode+"-count"].textContent.includes(r.held.toLocaleString("en-US")+"/8,160"));
      assert.equal(el[mode+"-load"].disabled,!r.firstFailure);
      if(r.firstFailure){
        el[mode+"-load"].onclick();
        assert.equal(el.prefix.textContent,r.firstFailure);
        assert.equal(el[mode+"-pred"].dataset.bad,"true");
        assert(el.bits.focused);
        const direct=evaluate(w,[[[...r.firstFailure].map(Number),Number(el.truth.textContent==="On")]]);
        assert.equal(direct.correct,0);
        assert.equal(Math.sign(predict(w,r.firstFailure)),el[mode+"-pred"].textContent.startsWith("On")?1:-1);
        replays++;
      }
      rows++;cases+=8190;
    }
  }
}
el.bits.value="102";el.bits.input();assert.equal(el.bits.attrs["aria-invalid"],"true");
assert(el.next.disabled&&el.last.disabled);
el.bits.value="1".repeat(32);el.bits.input();el.last.onclick();assert.match(el.step.textContent,/32 of 32/);
console.log(rows+" configurations, "+cases+" classifications, "+replays+" first-failure replays and control checks passed.");
