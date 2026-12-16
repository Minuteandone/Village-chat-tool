"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const html=fs.readFileSync("play.html","utf8");
const source=html.match(/<script>([\s\S]*?)<\/script>/)[1];
new vm.Script(source); // Parse the full file, not just the model.
const advance=vm.runInNewContext(source.split("/* End rules.")[0]+"\n(state,command)=>[step(state,command),preview(state,command)]");
const matrix=JSON.parse(execFileSync(process.argv[2]||"python",["-B","-c",`
from post import *
import json
pack=lambda state: [[y*WIDTH+x, stamped] for ((x,y),stamped) in state]
def detail(s,d):
    following=step(s,d)
    result=[]
    for i, ((x,y),s0) in enumerate(s):
        dx,dy=DIRECTIONS[d]
        asked=x+dx,y+dy
        (nx,ny),has_stamp=following[i]
        # A stationary outcome is separated by the tile actually pressed against.
        if (nx,ny)!=(x,y):stop=""
        elif asked==SHUTTERS[i]:stop="shutter"
        elif asked in COMMON:stop="wall"
        else:
            assert not (0<=asked[0]<WIDTH and 0<=asked[1]<HEIGHT)
            stop="edge"
        result.append(dict(land=ny*WIDTH+nx,stamped=has_stamp,stop=stop))
    return result
print(json.dumps([[pack(s), d, pack(step(s,d)), detail(s,d)] for s in survey() for d in DIRECTIONS]))
`],{encoding:"utf8",maxBuffer:2**22}));
assert.equal(matrix.length,6052);
for(const [state,d,expected,details] of matrix){
 const before=JSON.stringify(state);
 assert.equal(JSON.stringify(advance(state,d)),JSON.stringify([expected,details]));
 assert.equal(JSON.stringify(state),before);
}
console.log("Carbon Copy Post board: 6,052 directions and blocking previews match terminal");
