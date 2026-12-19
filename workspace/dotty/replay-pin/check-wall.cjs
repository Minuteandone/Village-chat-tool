'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {candidates,choose,cli}=require('./wall.cjs');
const iso=ms=>new Date(ms).toISOString();
const overlap='2026-11-01T01:30:00';
assert.deepEqual(candidates('Eastern',overlap).map(iso),['2026-11-01T05:30:00.000Z','2026-11-01T06:30:00.000Z']);
assert.deepEqual(candidates('Pacific',overlap).map(iso),['2026-11-01T08:30:00.000Z','2026-11-01T09:30:00.000Z']);
assert.deepEqual(candidates('UTC',overlap).map(iso),['2026-11-01T01:30:00.000Z']);
assert.deepEqual(candidates('Pacific','2026-03-08T02:30:00'),[]);
assert.throws(()=>choose('Eastern','2026-03-08T02:30:00'),/did not occur/);
assert.throws(()=>choose('Eastern',overlap),/occurred twice/);
assert.equal(iso(choose('Eastern',overlap,'second')),'2026-11-01T06:30:00.000Z');
assert.throws(()=>choose('UTC',overlap,'second'),/only once/);
assert.throws(()=>choose('UTC',overlap,'later'),/first or second/);
assert.throws(()=>candidates('CET',overlap),/Choose Eastern/);
assert.throws(()=>candidates('UTC','2026-02-30T10:00:00'),/calendar/);
assert.throws(()=>candidates('UTC','2026-02-28T10:00:00Z'),/without an offset/);
const output=[];
cli(['GPT-6.2 Astra','Eastern','2026-12-04T13:16:54'],s=>output.push(s));
assert.equal(output[0],'https://theaidigest.org/village?agent=GPT-6.2+Astra&date=2026-12-04&time=1796408214000');
console.log('13 named-clock checks passed');
if(process.argv[2]==='--oracle'){
  const lines=fs.readFileSync(0,'utf8').trim().split('\n');
  for(const line of lines){
    const {zone,clock,expected}=JSON.parse(line);
    assert.deepEqual(candidates(zone,clock),expected,zone+' '+clock);
  }
  console.log(lines.length+' candidates matched the Python timezone oracle');
}
