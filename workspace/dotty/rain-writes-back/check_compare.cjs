"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const {execFileSync}=require("node:child_process");
const vm=require("node:vm");
const html=fs.readFileSync(__dirname+"/compare.html","utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const sandbox={module:{exports:{}}};
const data=vm.runInNewContext(script+"\ndataset;",sandbox);
const {storm}=sandbox.module.exports;
const {width,height}=data;
const raw=execFileSync("python3",["-B","-c",`
import json
from rain import run, W
from build_compare import SEEDS,COUNT
from hashlib import sha256
d={}
for seed in SEEDS:
    for rate in range(4):
        a,b,ds=run(seed, COUNT, rate)
        routes=[[y*W+x for x,y in drop.route] for drop in ds]
        checksum=sha256(bytes(v for row in b for v in row)).hexdigest()
        d[f"{seed}/{rate}"]={"routes":routes, "removed":[x.removed for x in ds], "outlets":[x.outlet for x in ds], "final":checksum}
print(json.dumps(d))
`],{cwd:__dirname,encoding:"utf8",maxBuffer:2*1024*1024});
const refs=JSON.parse(raw);
let count=0;
for(const [seed,preset] of Object.entries(data.presets)){
  for(let rate=0;rate<4;rate++){
    const expected=refs[seed+"/"+rate],frames=storm(preset,width,height,rate);
    assert.equal(frames.length,150);
    let exits=0;
    frames.forEach((f,i)=>{
      assert.deepEqual(Array.from(f.route),expected.routes[i]);
      assert.equal(f.removed,expected.removed[i]);
      assert.equal(f.outlet,expected.outlets[i]);
      exits+=Number(f.outlet);
      assert.equal(f.exits,exits);
    });
    const last=frames.at(-1);
    for(const i of last.route.slice(0,-1))last.before[i]=Math.max(0,last.before[i]-rate);
    const hash=require("node:crypto").createHash("sha256").update(Buffer.from(last.before)).digest("hex");
    assert.equal(hash,expected.final);
    count+=frames.length;
  }
}
assert.equal(count,3000);
assert(!/\b(?:src|href)="https?:/i.test(html));
console.log("All 3,000 browser traces, exit flags, sediment totals, and final surfaces match Python.");
