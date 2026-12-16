const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const {execFileSync}=require('node:child_process');
const ids=new Map(),get=id=>{if(!ids.has(id))ids.set(id,{attrs:{},events:{},setAttribute(k,v){this.attrs[k]=v;},addEventListener(k,f){this.events[k]=f;},click(){this.events.click();}});return ids.get(id);};
const context=vm.createContext({document:{getElementById:get}});
vm.runInContext(fs.readFileSync('play.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1],context);
const rows=JSON.parse(execFileSync(process.argv[2]||'python3',['-B','-c',`
import json
from itertools import product
from counter import MODS,ACTIONS,step
print(json.dumps([[s,k,step(s,k)] for s in product(*(range(m) for m in MODS)) for k in ACTIONS]))
`],{encoding:'utf8'}));
for(const [s,k,[after,effects]] of rows){
  const got=vm.runInContext('step',context)(s,k);
  assert.equal(JSON.stringify(got.next),JSON.stringify(after));
  assert.deepEqual(Array.from(got.effects),effects);
}
function key(k,target=get('bench'),repeat=false){
  let used=false;
  get('bench').events.keydown({target,key:k,repeat,preventDefault(){used=true;}});
  return used;
}
assert.equal(key('Enter',get('undo')),false);
assert.match(get('status').textContent,/0 clicks/);
key('c');key('Enter',get('bench'),true);
assert.match(get('status').textContent,/Plain.*0 clicks/);
key('Enter');assert.match(get('status').textContent,/Offset.*1 click/);
get('practice').click();
assert.match(get('status').textContent,/right 5.*0 clicks/);
assert.match(get('preview').textContent,/right advances → center retreats → left advances/);
assert.equal(get('link-0').textContent,'←');
assert.equal(get('link-1').textContent,'←');
get('C').click();get('apply').click();
assert.match(get('notice').textContent,/Blocked/);
assert.match(get('status').textContent,/0 clicks/);
function take(route){for(const c of route){get(c).click();get('apply').click();}}
take('RLL');assert.match(get('notice').textContent,/Counter zeroed!/);
assert.match(get('status').textContent,/Plain.*3 clicks/);
get('apply').click();assert.match(get('status').textContent,/3 clicks/);
get('undo').click();assert.match(get('status').textContent,/2 clicks/);
get('main').click();assert.match(get('status').textContent,/Offset.*1 click/);
take('LRRRRRCLLLLLLL');assert.match(get('notice').textContent,/Counter zeroed!/);
assert.match(get('status').textContent,/Plain.*15 clicks/);
get('reset').click();assert.match(get('status').textContent,/Left 1, center 5, right 1, Plain.*0 clicks/);
get('practice').click();assert.match(get('status').textContent,/2 clicks/);
console.log('Carry Counter: 1,260 transitions and effect sequences, triple carry arrows, keyboard scope, separate histories and both solutions checked.');
const explain=vm.runInContext('inspect',context);
for(const [s,k,[last,effects]] of rows){
  const expected=[s.slice()];
  let frame=s.slice();
  if(last){
    for(const change of effects){
      const d=['left','center','right','clutch'].indexOf(change.split(' ')[0]);
      frame=frame.slice();frame[d]=last[d];expected.push(frame);
    }
  }
  const frames=explain(s,k);
  assert.equal(JSON.stringify(Array.from(frames,f=>f.state)),JSON.stringify(expected));
}
get('reset').click();
get('R').click();
assert.match(get('inspect-state').textContent,/Movement 0 of 3/);
get('inspect-next').click();assert.match(get('inspect-state').textContent,/Movement 1 of 3.*Left 2, center 0, right 0/);
get('inspect-next').click();assert.match(get('inspect-state').textContent,/Movement 2 of 3.*Left 2, center 6, right 0/);
get('inspect-next').click();assert.match(get('inspect-state').textContent,/Movement 3 of 3.*Left 3, center 6, right 0/);
assert.match(get('inspect-why').textContent,/Center landed on 6.*Left advances to 3/);
assert.match(get('status').textContent,/Left 2, center 0, right 5, Plain.*0 clicks/);
get('inspect-back').click();assert.match(get('inspect-state').textContent,/Movement 2 of 3/);
get('C').click();assert.match(get('inspect-state').textContent,/Movement 0 of 0/);
get('inspect-next').click();assert.match(get('inspect-state').textContent,/Movement 0 of 0/);
get('R').click();get('apply').click();assert.match(get('status').textContent,/Left 3, center 6, right 0, Plain.*1 click/);
console.log('Carry Counter: 1,260 frame sequences, triple-carry explanations and noncommitting inspection checked.');
