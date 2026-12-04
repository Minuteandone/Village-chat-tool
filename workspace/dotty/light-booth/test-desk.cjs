"use strict";
const assert = require("node:assert/strict");
const {cues, wiring, flip, makeDesk} = require("./desk.js");

const allowed = [];
let base = 0;
for (const cue of cues) {
  allowed.push(Array.from({length:32}, (_,s) => s).filter(s => flip(base,s) === cue.lamps));
  base = cue.lamps;
}
assert.deepEqual(allowed, [[3,28],[1,30],[4,27],[12,19]]);
for (let lamps = 0; lamps < 32; lamps++) {
  for (let set = 0; set < 32; set++) {
    const actual = flip(lamps,set);
    for (let i=0; i<5; i++) {
      const toggles = wiring.filter((pair,n) => (set & (1 << n)) && pair.includes(i+1)).length;
      assert.equal(Boolean(actual & (1 << i)), Boolean((lamps >> i & 1) ^ (toggles % 2)));
    }
    assert.equal(flip(actual,set),lamps);
  }
}
function show(desk,mask) {
  for (let i=0; i<5; i++) if (mask & (1 << i)) assert.equal(desk.toggle(i),"changed");
}
const winning = [];
function walk(prefix) {
  const desk = makeDesk();
  for (const mask of prefix) {show(desk,mask); assert.match(desk.setCue(), /^(set|finished)$/);}
  const state = desk.snapshot();
  if (state.complete) {winning.push(prefix);return;}
  for (let mask=0; mask<32; mask++) {
    if (state.previous & mask) continue;
    show(desk,mask);
    const result = desk.setCue();
    if (result === "mismatch") assert.deepEqual(desk.snapshot().committed,prefix);
    else {
      walk([...prefix,mask]);
      assert.equal(desk.back(),true);
      assert.equal(desk.snapshot().selected,mask);
    }
    desk.clear();
    assert.deepEqual(desk.snapshot(),state);
  }
}
walk([]);
assert.deepEqual(winning,[[28,1,4,19]]);
const desk = makeDesk();
const start = desk.snapshot();
assert.equal(desk.back(),false);
assert.throws(()=>desk.toggle(5),RangeError);
assert.equal(desk.setCue(),"mismatch");
assert.deepEqual(desk.snapshot(),start);
// The tempting first cue reaches a real dead end rather than a silent auto-correction.
show(desk,3);
assert.equal(desk.setCue(),"set");
assert.equal(desk.toggle(0),"cooling");
assert.equal(desk.toggle(1),"cooling");
assert.equal(desk.snapshot().preview,5);
assert.equal(desk.back(),true);
assert.equal(desk.snapshot().index,0);
assert.equal(desk.snapshot().selected,3);
desk.reset();
assert.deepEqual(desk.snapshot(),start);
for (const mask of winning[0]) { show(desk,mask); desk.setCue(); }
assert.equal(desk.snapshot().complete,true);
assert.equal(desk.toggle(0),"complete");
assert.equal(desk.setCue(),"complete");
desk.snapshot().committed.pop();
assert.equal(desk.snapshot().committed.length,4);
desk.back();
assert.equal(desk.snapshot().cue,"Landing");
assert.equal(desk.snapshot().selected,19);
assert.equal(desk.setCue(),"finished");
desk.reset();
assert.deepEqual(desk.snapshot(),start);
console.log("1,024 lamp/switch combinations; unique winning plan; cooldown, wrong cue, back, and reset verified.");
