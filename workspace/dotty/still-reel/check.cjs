'use strict';
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {frame, sample, GRID} = require('./reel.cjs');

for (let t = 0; t <= GRID; t++) {
  assert.equal(frame(t).equal, t % 18 === 0);
}
assert.deepEqual(sample(8).map(r => [r.slow, r.fast]), Array.from({length:8}, (_,i) => [18*i,18*i]));
assert.deepEqual(sample(9).map(r => r.fast), [0,32,64,96,128,16,48,80,112]);
assert.equal(sample(9).filter(r => r.equal).length, 1);
for (const [i,r] of sample(16).entries()) assert.equal(r.gap, i % 2 ? 72 : 0);
assert.throws(() => frame(-1), RangeError);
assert.throws(() => sample(7), RangeError);
const svg = readFileSync(join(__dirname,'contact-sheet.svg'),'utf8');
assert.equal(svg,execFileSync(process.execPath,[join(__dirname,'draw.cjs')],{encoding:'utf8'}));
const phases = [...svg.matchAll(/data-tick="(\d+)"[\s\S]*?data-phase="(\d+)"[\s\S]*?data-phase="(\d+)"/g)]
  .map(m=>m.slice(1).map(Number));
assert.deepEqual(phases,[[0,0,0],[9,9,81],[18,18,18],[16,16,32]]);
console.log('Exact 8/9/16-shot layouts and all 145 grid times verified; SVG rebuild matches.');
