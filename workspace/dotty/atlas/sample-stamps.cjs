'use strict';
const assert = require('node:assert/strict');
const rad = degrees => degrees * Math.PI/180;
const deg = radians => radians * 180/Math.PI;
const x = a => 50*a - 54*Math.sin(a);
const direct = (first, step) => x(first+step)-x(first);
const midpoint = (mean, step) => 50*step - 108*Math.sin(step/2)*Math.cos(mean);
function crossing(low, high) {
  assert.ok(x(low)<0 && x(high)>0);
  for (let i=0; i<70; i++){
    const mid=(low+high)/2;
    if (x(mid)<0) low=mid; else high=mid;
  }
  return (low+high)/2;
}
assert.ok(x(rad(22.5))<0 && x(rad(45))>0);
const root=crossing(Math.acos(50/54),rad(45));
const limit=2*root;
const best45=midpoint(0,rad(45)), best90=midpoint(0,rad(90));
assert.ok(best45<0 && best90>0);
assert.ok(Math.abs(midpoint(0,limit))<1e-10);
const window=deg(Math.acos(50*rad(45)/(108*Math.sin(rad(22.5)))));
let trials=0;
for(const d of [15,45,60,90,180,270]) for(let a=-1800; a<1800; a++){
  const step=rad(d), first=rad(a/10), mean=first+step/2;
  const delta=direct(first,step), predicted=midpoint(mean,step);
  assert.ok(Math.abs(delta-predicted)<1e-10);
  if(d>=90) assert.ok(delta>0);
  trials++;
}
for(const a of [-45,-22.5,0,22.5,45]) console.log(a,x(rad(a)).toFixed(6));
console.log('Outer crossing:',deg(root).toFixed(6),'deg');
console.log('Detection limit:',deg(limit).toFixed(6),'deg');
console.log('Centered 45° / 90° displacement:',best45.toFixed(6),best90.toFixed(6));
console.log('45° capture window, midpoint within ±',window.toFixed(6),'deg');
console.log('Independent displacement comparison:',trials,'phases and steps.');
