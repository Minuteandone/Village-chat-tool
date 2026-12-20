'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const terminal=require('./counter.cjs');
const html=fs.readFileSync(__dirname+'/play.html','utf8');
const sandbox={module:{exports:{}}};
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],sandbox);
const {choices,rooms}=sandbox.module.exports;
let rows=0, options=0;
for(const [name,{start,goal}] of Object.entries(terminal.rooms)){
  assert.equal(rooms[name].start,start); assert.equal(rooms[name].goal,goal);
  for(const row of terminal.census(goal).dist.keys()){
    const left=Array.from(choices(row),x=>x.row).sort();
    assert.deepEqual(left,terminal.indexedMoves(row),row);
    rows++;options+=left.length;
  }
}
assert.equal(rows,2580);
assert.equal(options,8328);
console.log(rows+' row previews and '+options+' move options match the terminal model.');
