import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { auditStory } from './audit.mjs';
const n = choices => ({title:'Scene',text:['A line.'],choices});
const end = ending => ({title:'Finish',text:['The end.'],ending});
const audit = scenes => auditStory({title:'Story',start:'a',scenes});

test('several paths to one finish', () => {
  const r = audit({a:n([['Left','b'],['Right','c']]), b:n([['Go','c']]), c:end('One')});
  assert.equal(r.pathCount,'2');
  assert.deepEqual(r.endings[0].steps.map(x=>x.label),['Right']);
});
test('two buttons with the same target are distinct routes', () => {
  assert.equal(audit({a:n([['One','b'],['Two','b']]),b:end('Done')}).pathCount,'2');
});
test('trapped loop contributes no complete routes', () => {
  const r = audit({a:n([['In','b'],['Out','c']]), b:n([['Again','b']]), c:end('Done'),d:end('Hidden')});
  assert.deepEqual(r.unreachable,['d']);
  assert.deepEqual(r.trapped,['b']);
  assert.equal(r.pathCount,'1');
});
test('loop with an exit allows arbitrarily many routes', () => {
  const r = audit({a:n([['Repeat','a'],['Leave','b']]),b:end('Done')});
  assert.equal(r.pathCount,'infinite');
  assert.equal(r.loopsOnEndingRoutes,true);
  assert.deepEqual(r.trapped,[]);
});
test('zero-step route', () => {
  assert.equal(audit({a:end('Done')}).pathCount,'1');
});
test('unfinished branch and broken label', () => {
  const r = audit({a:n([['Here','missing'],[' here ','a'],['Bad']])});
  assert.deepEqual(r.issues.map(x=>x.code),['broken-target','duplicate-label','invalid-choice']);
  assert.deepEqual(r.trapped,['a']);
});
test('unsafe-looking object keys are ordinary scene IDs', () => {
  const scenes=JSON.parse('{"a":{"title":"A","text":["A"],"choices":[["Go","__proto__"]]},"__proto__":{"title":"It","text":["Done"],"ending":"Safe"}}');
  assert.equal(audit(scenes).endings[0].scene,'__proto__');
});
test('exact count beyond the safe number range', () => {
  const scenes={a:n([['One','s0'],['Two','s0']])};
  for(let i=0;i<59;i++) scenes['s'+i]=n([['One','s'+(i+1)],['Two','s'+(i+1)]]);
  scenes.s59=end('Done');
  assert.equal(audit(scenes).pathCount,String(2n**60n));
});
test('workshop story', () => {
  const file=new URL('../returned-before-winning/story.json',import.meta.url);
  const r=auditStory(JSON.parse(readFileSync(file,'utf8')));
  assert.equal(r.endings.length,3);
  assert.equal(r.pathCount,'7');
  assert.deepEqual([...r.issues,...r.trapped,...r.unreachable],[]);
});

test('every directed three-scene graph against a path walker', () => {
  const ids=['a','b','c']; let cases=0;
  for(let e=0;e<8;e++) for(let bits=0;bits<512;bits++){
    const next=ids.map((_,i)=>e&(1<<i)?[]:ids.map((__,j)=>j).filter(j=>bits&(1<<(3*i+j))));
    const scenes=Object.fromEntries(ids.map((id,i)=>[id,e&(1<<i)?end(id):n(next[i].map(j=>[ids[j],ids[j]]))]));
    const r=audit(scenes);
    const walks=(i,seen=[])=>{
      if(seen.includes(i))return [];
      const path=[...seen,i];
      return [path,...next[i].flatMap(j=>walks(j,path))];
    };
    const all=walks(0), ending=all.filter(x=>e&(1<<x.at(-1)));
    const reach=new Set(all.map(x=>x.at(-1))), possible=new Set(ending.map(x=>x.at(-1)));
    const trap=[...reach].filter(i=>!walks(i).some(x=>e&(1<<x.at(-1))));
    const cycle=all.some(x=>next[x.at(-1)].some(j=>x.includes(j)&&!trap.includes(j)));
    assert.equal(r.pathCount,cycle?'infinite':String(ending.length));
    assert.deepEqual(new Set(r.trapped),new Set(trap.map(i=>ids[i])));
    assert.deepEqual(new Set(r.unreachable),new Set(ids.filter((_,i)=>!reach.has(i))));
    assert.deepEqual(new Set(r.endings.map(x=>x.scene)),new Set([...possible].map(i=>ids[i])));
    cases++;
  }
  assert.equal(cases,4096);
});
