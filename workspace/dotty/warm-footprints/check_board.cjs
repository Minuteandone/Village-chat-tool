const {readFileSync}=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const source=readFileSync('play.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
const elements={};
const get=k=>elements[k]??={setAttribute(){},focus(){},events:{},addEventListener(k,f){this.events[k]=f;}};
const ctx=vm.createContext({document:{getElementById:get}});
vm.runInContext(source+'\nthis.model={F,preview,won,initial};',ctx);
const {F,preview,won,initial}=ctx.model;
const py=execFileSync(process.argv[2]||'python3',['-B','-c',`
import footprints as g,json
states,_=g.census()
idx=lambda p:6*p[0]+p[1]
# Remap the compact terminal mask into browser cell positions.
mask=lambda m:sum(1<<idx(p) for p,b in g.BITS.items() if m&b)
rows=[]
for state in states:
 row=[idx(state[0]),mask(state[1]),g.delivered(state)]
 for key in 'NESW':
  (p,m),track=g.slide(state,key)
  row.append([idx(p),mask(m),[idx(t) for t in track],bool(track and state[1]&g.BITS[p])])
 rows.append(row)
print(json.dumps([g.FLOOR,rows]))
`],{maxBuffer:2**22});
const [floor,rows]=JSON.parse(py);
assert.deepEqual(Array.from(F),floor);
for(const [pos,warm,done,...replies] of rows){
 assert.equal(won({pos,warm}),done);
 for(const [i,d] of [...'NESW'].entries()){
  const a=preview({pos,warm},d),[p,m,path,old]=replies[i];
  assert.deepEqual([a.pos,a.warm,Array.from(a.path),a.cause==='warm tile'],[p,m,path,old]);
 }
}
const status=()=>get('state').textContent;
get('E').events.click(); assert.match(get('preview').textContent,/blocked/); assert(get('apply').disabled);
for(const d of 'NSWNSEWWWSSE'){
 get(d).events.click();assert(!get('apply').disabled);get('apply').events.click();
}
assert.match(status(),/12 slides.*Delivered/);assert(get('N').disabled);
get('undo').events.click();assert.match(status(),/11 slides/);
get('reset').events.click();assert.match(status(),/0 slides.*A, B, C/);
console.log(rows.length*4+' browser movement previews matched Python; win, undo, reset passed.');
