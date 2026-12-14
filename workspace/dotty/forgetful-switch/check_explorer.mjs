import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import {H,words,step,logit,train} from "./train.mjs";

const page=fs.readFileSync(new URL("explore.html",import.meta.url),"utf8");
const ids=[...page.matchAll(/ id="([^"]+)"/g)].map(m=>m[1]);
assert.equal(new Set(ids).size,ids.length);
const el=Object.fromEntries(ids.map(name=>[name,{value:name==="bits"?"10100":"",dataset:{},attr:{},textContent:"",setAttribute(k,v){this.attr[k]=v;},addEventListener(k,fn){this[k]=fn;}}]));
const context=vm.createContext({document:{getElementById:id=>el[id]}});
vm.runInContext(page.match(/<script>([\s\S]+)<\/script>/)[1],context);
const seeds=[2,7,8], trainData=[1,2,3,4].flatMap(words), weights=seeds.map(s=>train(s,trainData));
const predict=vm.runInContext("predict",context);
const embedded=JSON.parse(vm.runInContext("JSON.stringify(models)",context));
assert.deepEqual(embedded.map(m=>m.weights),weights);
const parsed=JSON.parse(vm.runInContext("JSON.stringify(bounds)",context));
const old=JSON.parse(fs.readFileSync(new URL("audit.json",import.meta.url),"utf8"));
const grid=JSON.parse(fs.readFileSync(new URL("grid.json",import.meta.url),"utf8"));
assert.equal(parsed.wide,old.find(x=>x.seed===7).minSignedLogit);
assert.equal(parsed.grid,grid.grids.find(x=>x.N===64).minSignedLogit);
assert.equal(el["wide-value"].textContent,"−22.20");
assert.equal(el["grid-value"].textContent,"+1.76");
assert(el["wide-point"].attr.cx<170 && el["grid-point"].attr.cx>170);
assert.equal(el["trace-point"].attr.visibility,"hidden");
let comparisons=0;
for(let n=1;n<=8;n++)for(const [digits,expected] of words(n)){
  const bits=digits.join("");
  for(const [i,w] of weights.entries()){
    const h=digits.reduce((s,b)=>step(w,s,b),Array(H).fill(0));
    const score=logit(w,h);
    assert.equal(predict(embedded[i].weights,bits),score);
    el.bits.value=bits;el.bits.input();el.end.onclick();
    assert.equal(el.truth.textContent,expected?"On":"Off");
    assert.equal(el["model"+seeds[i]].textContent,score>=0?"On":"Off");
    if(seeds[i]===7){
      const margin=(expected?1:-1)*score;
      assert(margin>=parsed.grid);
      assert.match(el["trace-margin"].textContent,/actual margin: \+/);
      assert(el["trace-point"].attr.cx>170 && el["trace-point"].attr.cx<=332);
      assert.equal(el["trace-point"].attr.visibility,"visible");
    }
    comparisons++;
  }
}
el.failure.onclick();
assert.equal(el.model8.textContent,"Waiting");
for(let i=1;i<=4;i++){
  el.next.onclick();
  assert.equal(el.step.textContent,"Step "+i+" of 5");
  assert.match(el.feedback.textContent,/All right/);
}
el.next.onclick();assert.match(el.feedback.textContent,/Wrong: seed 8/);
assert(el.next.disabled && el.end.disabled);
el.prev.onclick();assert.match(el.feedback.textContent,/All right/);
el.start.onclick();assert.equal(el.prefix.textContent,"none");
el.contrast.onclick();assert.equal(el.bits.value,"00100");el.end.onclick();assert.match(el.feedback.textContent,/All right/);
for(const bad of ["1012","1".repeat(33)]){
  el.bits.value=bad;el.bits.input();assert(el.next.disabled);assert.equal(el.bits.attr["aria-invalid"],"true");assert.equal(el["trace-point"].attr.visibility,"hidden");
}
el.bits.value="1".repeat(32);el.bits.input();el.end.onclick();assert.equal(el.step.textContent,"Step 32 of 32");
console.log(comparisons+" model/string comparisons and navigation, presets, bounds and invalid input passed.");
