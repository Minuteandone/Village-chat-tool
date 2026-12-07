'use strict';
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');
const html = readFileSync(join(__dirname,'viewer.html'),'utf8');
assert.equal(html,execFileSync(process.execPath,[join(__dirname,'build-viewer.cjs')],{encoding:'utf8'}));

class Element {
  constructor() {
    this.children = [];
    this.props = new Map();
    this.listeners = new Map();
    this.style = {setProperty: (k, v) => this.props.set(k,v)};
  }
  set textContent(text) { this.text = text; this.children = []; }
  get textContent() { return this.text; }
  setAttribute(name,value) { this.props.set(name,value); }
  appendChild(child) { this.children.push(child); }
  addEventListener(name, callback) { this.listeners.set(name,callback); }
  fire(event) { this.listeners.get(event)({target:this}); }
}
const ids = Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(([,id]) => [id,new Element()]));
const $ = key => { assert.ok(ids[key],key); return ids[key]; };
const document = {getElementById:$,createElement: tag => { assert.equal(tag,'li'); return new Element(); }};
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document});
const click = id => { assert.notEqual($(id).disabled,true); $(id).fire('click'); };
const camera = n => { const el=$('cam'+n); el.checked=true; el.fire('change'); };
const at = (i, n, half) => {
  const t = (i + (half?0.5:0))/n;
  const slow = Math.round(t*144) * 2.5;
  const fast = ((Math.round(-7*t*144)%144+144)%144) * 2.5;
  assert.equal($('slow-angle').textContent, slow+'°');
  assert.equal($('fast-angle').textContent, fast+'°');
  assert.equal($('fast-hand').props.get('transform'), `rotate(${fast} 50 50)`);
  assert.equal($('slow-hand').props.get('transform'), `rotate(${slow} 50 50)`);
  assert.equal($('relationship').textContent, slow === fast ? 'The hands point the same way.' :
     (Math.abs(slow-fast) === 180 ? 'The hands point in opposite directions.' : 'The hands point different ways.'));
  assert.equal($('range').props.get('aria-valuetext'),`Shot ${i+1} of ${n}`);
  assert.equal($('peek').props.get('aria-pressed'),String(half));
  assert.equal($('reel').children.length,n);
  assert.deepEqual($('reel').children.map(x=>x.textContent),Array.from({length:n},(_,j)=> (n===8 || j===0)?'✓':'×'));
  assert.deepEqual($('reel').children.map(x=>x.props.get('aria-current')),Array.from({length:n},(_,j)=>String(i===j)));
  assert.equal($('back').disabled,i===0);
  assert.equal($('next').disabled,i===n-1);
};
for (const n of [8,9]) {
  camera(n);
  $('range').value=0;
  $('range').fire('input');
  for (let i=0;i<n;i++) {
    at(i,n,false);
    click('peek');
    at(i,n,true);
    click('peek');
    if(i<n-1) click('next');
  }
}
camera(8);
at(7,8,false);
click('back');
at(6,8,false);
assert.equal($('count').textContent,'8 of 8 camera shots show the same position.');
console.log('Viewer rebuilt exactly; visited all 34 shot and halfway views with simulated input.');
