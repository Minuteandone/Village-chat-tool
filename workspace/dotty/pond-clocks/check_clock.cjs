"use strict";
const assert = require("node:assert/strict");
const {execFileSync} = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const html = fs.readFileSync(path.join(__dirname, "clock.html"), "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const sandbox = {module:{exports:{}}};
vm.runInNewContext(script, sandbox);
const {spec,phaseAt,lanesAt,wrap,atTime,audioTick,chord} = sandbox.module.exports;
const expected = JSON.parse(execFileSync("python3", ["-B","-c",
  "import json; from score import events, cycle; print(json.dumps(events(cycle())))"], {cwd:__dirname,encoding:"utf8"}));
const actual = [];
for (let t=0;t<spec.cycle;t++) {
  assert.equal(atTime(0,t*spec.tickMs),t);
  lanesAt(t).forEach((hit,i)=>{
    if(hit) actual.push([t,i]);
    const phase=phaseAt(t,spec.lanes[i]);
    assert(phase>=0&&phase<spec.lanes[i].period);
  });
}
assert.deepEqual(actual,expected);
assert.equal(spec.tickMs,250);
assert.equal(chord,26);
assert.equal(wrap(-1),279);
assert.equal(wrap(280),0);
assert.equal(atTime(278,499),279);
assert.equal(atTime(278,500),0);
assert.equal(atTime(26,-1),26);
assert.equal(atTime(26,70000),26);
const embedded = html.match(/<source src="data:audio\/mpeg;base64,([A-Za-z0-9+/=]+)"/)[1];
assert.deepEqual(Buffer.from(embedded,"base64"),fs.readFileSync(path.join(__dirname,"three-clocks.mp3")));
assert(!/\b(?:src|href)="(?!data:)/i.test(html));
assert.equal(audioTick(0),0);
assert.equal(audioTick(6.499),25);
assert.equal(audioTick(6.5),26);
assert.equal(audioTick(10.5),39);
console.log("All 280 ticks match the score’s 131 strikes; scrubbing wraps exactly; embedded audio is byte-identical.");
