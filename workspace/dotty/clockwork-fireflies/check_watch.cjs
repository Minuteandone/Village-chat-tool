const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const {execFileSync}=require('node:child_process');
class Element{
  constructor(){this.children=[];this.attributes={};this.events={};this.textContent='';this.innerHTML='';}
  append(...nodes){this.children.push(...nodes);}
  replaceChildren(...nodes){this.children=nodes;}
  setAttribute(k,v){this.attributes[k]=v;}
  addEventListener(k,f){this.events[k]=f;}
  click(){if(!this.disabled)this.events.click();}
  focus(){this.focused=true;}
}
const ids=new Map(),get=id=>{if(!ids.has(id))ids.set(id,new Element());return ids.get(id);};
const box=vm.createContext({document:{getElementById:get,createElement:()=>new Element()}});
const code=fs.readFileSync('watch.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
vm.runInContext(code,box);
const rows=JSON.parse(execFileSync(process.argv[2]||'python3',['-B','-c',`
from itertools import product
import json
from fireflies import step
print(json.dumps([[s,step(s)] for s in product(range(5),repeat=6)]))
`],{encoding:'utf8',maxBuffer:5e6}));
const apply=vm.runInContext('step',box);
for(const [before,expected] of rows){
  const {after,waves}=apply(before);
  assert.equal(JSON.stringify([after,waves]),JSON.stringify(expected));
}
const census=JSON.parse(fs.readFileSync('census.json','utf8'));
assert.equal(get('back').disabled,true);
get('next').click();
assert.equal(get('waves-b').children.length,3);
get('waves-b').children[2].click();
assert.match(get('notice').textContent,/Ring B, tick 1: wave 2, 5/);
assert.equal(get('ring-b').children[4].attributes['data-fire'],'true');
assert.equal(get('ring-b').children[5].attributes['data-fire'],'false');
assert.equal(get('waves-b').children[2].focused,true);
for(let t=2;t<=15;t++){
  get('next').click();
  for(const [k,tag] of [['together','a'],['cycling','b']]){
    const run=census[k],index=t-1;
    const f=run.frames[index<run.frames.length?index:run.repeat_start+((index-run.repeat_start)%run.period)];
    assert.equal(get('clocks-'+tag).textContent,'Clocks 1–6: '+f.after.join(' · '));
  }
}
assert.match(get('notice').textContent,/Tick 15.*A 6/);
get('back').click();assert.match(get('notice').textContent,/Tick 14/);
get('swap').children[5].click();assert.equal(get('back').disabled,true);
assert.match(get('notice').textContent,/positions 6 and 1/);
assert.match(get('clocks-b').textContent,/4 · 1 · 2 · 2 · 3 · 0/);
get('next').click();get('rewind').click();
assert.match(get('clocks-b').textContent,/4 · 1 · 2 · 2 · 3 · 0/);
get('restore').click();
assert.match(get('clocks-b').textContent,/0 · 1 · 2 · 2 · 3 · 4/);
get('next').click();get('back').click();
assert.equal(get('next').focused,true);
console.log(`Clockwork Fireflies: ${rows.length} full wave traces; timeline, wave focus, wrapping swap, rewind and restore passed.`);
