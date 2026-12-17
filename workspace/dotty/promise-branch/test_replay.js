"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const html=fs.readFileSync(__dirname+"/replay.html","utf8");
const core=html.split("<script>")[1].split("const order=[];")[0];
const evaluate=vm.runInNewContext(core+"\nreplay");
const code=[
  "import json, trial",
  "print(json.dumps([(o[:i], k, l, r.attempts, r.receipts)",
  " for o in trial.schedules() for i in range(5) for k in (False, True)",
  " for l in (False, True) for r in (trial.play(o[:i], k, l),)]))",
].join("\n");
const cases=JSON.parse(execFileSync("python",["-B","-c",code],{cwd:__dirname,encoding:"utf8"}));
for(const [order,keyed,lost,attempts,accepted] of cases){
  const r=evaluate(order,keyed,lost);
  assert.deepEqual([...r.attempts],attempts);
  assert.deepEqual([...r.accepted],accepted);
  assert.equal(r.trace.length,order.length);
}
console.log(cases.length+" replay prefixes matched the independent Python model");
