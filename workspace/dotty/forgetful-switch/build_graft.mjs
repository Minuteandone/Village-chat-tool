import fs from "node:fs";
import assert from "node:assert/strict";
import {words,train} from "./train.mjs";
const base=name=>new URL(name,import.meta.url);
const report=JSON.parse(fs.readFileSync(base("graft.json"),"utf8"));
const weights=Object.fromEntries([2,4,7,8].map(s=>[s,train(s,[1,2,3,4].flatMap(words))]));
const pairs=report.pairs.map(({base,donor,alignment,rows})=>{
  assert.equal(rows.length,32);
  for(const [i,row] of rows.entries()){
    assert.equal(row.mode,i<16?"raw":"aligned");
    assert.equal(row.units.reduce((m,n)=>m|1<<(n-1),0),i%16);
  }
  return {base,donor,align:alignment.permutation.map((p,i)=>[p,alignment.sign[i]]),
    rows:rows.map(r=>[r.train,r.held,r.firstFailure])};
});
const template=fs.readFileSync(base("graft.template"),"utf8");
assert.equal(template.split("@@DATA@@").length,2);
const html=template.replace("@@DATA@@",JSON.stringify({weights,pairs}));
if(process.argv.includes("--check")){
  assert.equal(fs.readFileSync(base("graft.html"),"utf8"),html,"stale graft desk");
  console.log("Graft desk rebuilt byte for byte.");
}else fs.writeFileSync(base("graft.html"),html);
