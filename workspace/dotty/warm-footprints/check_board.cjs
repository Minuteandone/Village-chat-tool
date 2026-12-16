const {readFileSync}=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const source=readFileSync('play.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
const elements={};
const get=k=>elements[k]??={setAttribute(){},focus(){},events:{},addEventListener(k,f){this.events[k]=f;}};
const ctx=vm.createContext({document:{getElementById:get}});
vm.runInContext(source+'\nthis.model={F,preview,won,initial,rowText};',ctx);
const {F,preview,won,initial,rowText}=ctx.model;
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
// Independently check every visible label against the terminal floor and warm mask.
let labels=0;
for(const [pos,warm,done,...replies] of rows){
 for(const [landing, ,track] of replies){
  for(let y=0;y<floor.length;y++){
   const fields=rowText({pos,warm},{pos:landing,path:track},y).slice(0,-1).split('; ');
   assert.equal(fields.length,6);
   for(let x=0;x<6;x++){
    const i=y*6+x,c=floor[y][x],warmTile=(warm>>>i)&1;
    const kind=({'#':'wall','X':'exit','A':'beacon A','B':'beacon B','C':'beacon C'})[c]??'floor';
    const expected=['Column '+(x+1)+': '+(c==='#'?'':warmTile?'warm ':'cold ')+kind];
    if(i===pos)expected.push('you are here');
    if(track.includes(i))expected.push(i===landing?'preview landing':'preview path');
    assert.equal(fields[x],expected.join(', '));labels++;
   }
  }
 }
}
assert.match(get('row-5').textContent,/warm floor, you are here/);
get('N').events.click();
assert.match(get('row-4').textContent,/cold beacon B, preview landing/);
get('apply').events.click();
assert.match(get('row-4').textContent,/warm beacon B, you are here/);
get('undo').events.click();
assert.match(get('row-4').textContent,/cold beacon B/);
get('reset').events.click();
console.log(labels+' text map labels checked, plus live-state rendering in simulation.');
const status=()=>get('state').textContent;
get('E').events.click(); assert.match(get('preview').textContent,/blocked/); assert(get('apply').disabled);
for(const d of 'NSWNSEWWWSSE'){
 get(d).events.click();assert(!get('apply').disabled);get('apply').events.click();
}
assert.match(status(),/12 slides.*Delivered/);assert(get('N').disabled);
get('undo').events.click();assert.match(status(),/11 slides/);
get('reset').events.click();assert.match(status(),/0 slides.*A, B, C/);
console.log(rows.length*4+' browser movement previews matched Python; win, undo, reset passed.');
