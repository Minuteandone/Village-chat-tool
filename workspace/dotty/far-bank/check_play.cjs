"use strict";
const {readFileSync}=require("node:fs"), assert=require("node:assert/strict"),vm=require("node:vm");
const terminal=require("./puzzle.cjs");
const text=readFileSync(__dirname+"/play.html","utf8").split("<script>")[1].split("const g=map(ROWS)")[0];
const inspect=vm.runInNewContext(text+"\ninspect");
const g=terminal.map(terminal.ROWS), queue=[g.initial], seen=new Set([JSON.stringify(g.initial)]);
const counts={walk:0,push:0,bridge:0,blocked:0};
for(const s of queue)for(let d=0;d<4;d++){
 const before=JSON.stringify(s),expected=terminal.play(g,s,d),result=inspect(g,s,d);
 assert.equal(JSON.stringify(s),before);
 assert.equal(JSON.stringify(result.next),JSON.stringify(expected));
 if(!expected){counts.blocked++;assert.equal(result.marks.length,0);continue;}
 const made=expected.filled.length>s.filled.length;
 const kind=made?"bridge":s.cargo.includes(expected.p)?"push":"walk";counts[kind]++;
 assert.equal(result.marks[0],expected.p);
 assert.equal(result.marks.length,kind==="walk"?1:2);
 if(made){assert.ok(expected.filled.includes(result.marks[1]));assert.match(result.message,/becomes a bridge/);}
 const k=JSON.stringify(expected);if(!seen.has(k)){seen.add(k);queue.push(expected);}
}
assert.equal(queue.length,128);
assert.ok(Object.values(counts).every(n=>n>0));
console.log("512 choices matched terminal; preview classes:",counts);
const browserRecovery=vm.runInNewContext(text+"\nrecovery");
const {audit,check}=require("./recover.cjs");
const trails=[[g.initial,[],""]], visited=new Set([JSON.stringify(g.initial)]);
for(const [s,h,r] of trails){
  const a=audit(r), b=browserRecovery(h,s);
  assert.equal(a.undo,b.undo);
  assert.equal(a.distance,b.distance);
  for(let d=0;d<4;d++){
    const t=terminal.play(g,s,d);
    if(t&&!visited.has(JSON.stringify(t))){
      visited.add(JSON.stringify(t));trails.push([t,[...h,s],r+"NESW"[d]]);
    }
  }
}
assert.equal(trails.length,128);
assert.deepEqual(check(),{states:128,winning:74,stranded:54,longest:9});
console.log("Browser recovery and terminal agree from all 128 states; independent forward distances checked.");
