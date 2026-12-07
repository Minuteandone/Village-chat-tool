'use strict';
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {execFileSync} = require('node:child_process');
const run = name => execFileSync(process.execPath,[join(__dirname,name)],{encoding:'utf8'});
const svg = readFileSync(join(__dirname,'stamp-schedules.svg'),'utf8');
assert.equal(svg,run('draw-stamp-schedules.cjs'));
const values = new Map(run('sample-stamps.cjs').split('\n').slice(0,5).map(line=>line.split(' ').map(Number)));
const panels = [...svg.matchAll(/<g id="camera-([AB])" data-zero="(\d+)">([\s\S]*?)<\/g>/g)];
assert.equal(panels.length,2);
const traces = [];
for (const [,name,zero,panel] of panels) {
  const shots = [...panel.matchAll(/class="photo" data-angle="([^"]+)" data-position="([^"]+)"\s+cx="([^"]+)" cy="([^"]+)"/g)]
    .map(m=>m.slice(1).map(Number));
  assert.deepEqual(shots.map(x=>x[0]),name==='A'?[-45,0,45]:[-22.5,22.5]);
  for(const [angle,pos,cx,cy] of shots){
    assert.equal(pos,Number(values.get(angle).toFixed(3)));
    assert.ok(Math.abs((Number(zero)-cy)/46-values.get(angle))<0.00002);
    assert.ok(Math.abs((cx-116)*96/760-48-angle)<0.0001);
  }
  const points = panel.match(/<polyline points="([^"]+)" fill="none" stroke="#5e625f"/)[1].split(' ').map(Number);
  assert.equal(points.length,386);
  traces.push(points.map((q,i)=>i%2?Number((q-Number(zero)).toFixed(3)):q));
}
assert.deepEqual(traces[0],traces[1]); // Same movement and scales in both panels.
console.log('Five marks match independent positions; both panels use the same curve.');
