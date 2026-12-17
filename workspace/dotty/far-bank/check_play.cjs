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
