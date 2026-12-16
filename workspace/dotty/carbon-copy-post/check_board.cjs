"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const html=fs.readFileSync("play.html","utf8");
const source=html.match(/<script>([\s\S]*?)<\/script>/)[1];
new vm.Script(source); // Parse the full file, not just the model.
const advance=vm.runInNewContext(source.split("/* End rules.")[0]+"\n(state,command)=>step(state,command)");
const matrix=JSON.parse(execFileSync(process.argv[2]||"python",["-B","-c",`
from post import *
import json
pack=lambda state: [[y*WIDTH+x, stamped] for ((x,y),stamped) in state]
print(json.dumps([[pack(s), d, pack(step(s,d))] for s in survey() for d in DIRECTIONS]))
`],{encoding:"utf8",maxBuffer:2**22}));
assert.equal(matrix.length,6052);
for(const [state,d,expected] of matrix)assert.equal(JSON.stringify(advance(state,d)),JSON.stringify(expected));
console.log("Carbon Copy Post board: 6,052 directions match terminal");
