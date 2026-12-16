const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const {execFileSync}=require('node:child_process');
class Element {
  constructor(){this.children=[];this.textContent='';this.handlers={};this.attributes={};}
  append(...v){this.children.push(...v);}
  replaceChildren(...v){this.children=v;}
  addEventListener(k,f){this.handlers[k]=f;}
  setAttribute(k,v){this.attributes[k]=v;}
  click(){this.handlers.click();}
}
const ids=new Map(),get=id=>{if(!ids.has(id))ids.set(id,new Element());return ids.get(id);};
const context=vm.createContext({document:{getElementById:get,createElement:()=>new Element()}});
const code=fs.readFileSync('play.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
vm.runInContext(code,context);
const matrix=JSON.parse(execFileSync(process.argv[2]||'python3',['-B','-c',`
import json
from lock import BOARD,MOVES,advance
a=[]
for r,line in enumerate(BOARD):
    for c,t in enumerate(line):
        if t=='#':continue
        for b in range(8):
            for d in MOVES:
                a.append([[r,c,b],d,advance(BOARD,((r,c),b),d)])
print(json.dumps(a))
`],{encoding:'utf8'}));
for(const [s,k,expected] of matrix){
  const got=vm.runInContext(`inspect(${JSON.stringify(s)},'${k}')`,context);
  assert.deepEqual(got.next?Array.from(got.next):null,expected?[...expected[0],expected[1]]:null);
}
assert.equal(get('map').children.length,42);
const key=(arrow,target=get('station'),repeat=false)=>{
  let prevented=false;
  get('station').handlers.keydown({key:arrow,target,repeat,preventDefault(){prevented=true;}});
  return prevented;
};
assert.equal(key('ArrowDown',get('undo')),false);
assert.match(get('status').textContent,/0 moves/);
assert.equal(key('ArrowDown'),true);
assert.equal(key('ArrowLeft',get('station'),true),true);
assert.match(get('status').textContent,/1 move.*none/);
assert.equal(get('keys').children[3].children[1].textContent,'Gate 2 opens');
get('keys').children[3].click();
assert.match(get('status').textContent,/2 moves.*Open: 2/);
get('undo').click();
assert.match(get('status').textContent,/1 move.*none/);
get('reset').click();
for(const c of 'SWWWSNEEENNENNWWWWEEESSSSW')get('keys').children['NESW'.indexOf(c)].click();
assert.match(get('status').textContent,/26 moves.*Open: 1, 2, 3/);
assert.match(get('note').textContent,/Delivered/);
get('keys').children[1].click();
assert.match(get('status').textContent,/26 moves/);
get('undo').click();
assert.match(get('status').textContent,/25 moves/);
get('keys').children[3].click();
assert.match(get('note').textContent,/Delivered/);
console.log(`Afterimage Lock: ${matrix.length} Python comparisons; keyboard, previews, reset, and delivery passed.`);

const press=c=>get('keys').children['NESW'.indexOf(c)].click();
get('practice-room').click();
assert.equal(get('practice-room').attributes['aria-pressed'],'true');
assert.equal(get('map').children.length,4);
press('E');press('E');
assert.match(get('note').textContent,/blocked.*Gate 1 is closed/i);
assert.match(get('status').textContent,/1 move.*Open: none/);
press('W');press('E');
assert.match(get('keys').children[1].children[1].textContent,/Gate 1 closes beneath you/);
press('E');
assert.match(get('status').textContent,/4 moves.*Standing on closed gate 1/);
get('main-room').click();
assert.match(get('note').textContent,/26 moves/);
assert.equal(get('map').children.length,42);
get('practice-room').click();
assert.match(get('status').textContent,/4 moves.*Standing on closed gate 1/);
press('E');
assert.match(get('note').textContent,/Practice complete/);
assert.match(get('status').textContent,/5 moves.*Open: none/);
get('undo').click();
assert.match(get('status').textContent,/4 moves.*Standing on closed gate 1/);
get('reset').click();
assert.match(get('status').textContent,/0 moves/);
get('main-room').click();
assert.match(get('status').textContent,/26 moves/);
console.log('Afterimage Lock: five-move practice, blocked attempt, closed gate departure, and separate histories passed.');
