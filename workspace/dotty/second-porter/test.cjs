/* Certify the budgets by independent simultaneous search plus engine replays. */
const assert=require("node:assert/strict");
const {rooms,start,cue,cell,encodeTake,decodeTake}=require("./engine.js");
const options=Object.entries({N:[-1,0],E:[0,1],S:[1,0],W:[0,-1],".":[0,0]});
let total=0;
function solve(l) {
  // Search in product space; one vertex contains two physical positions.
  const tile=([y,x])=>l.rows[y]?.charAt(x)||"#";
  function neighbors(at, canEnter) {
    return options.flatMap(([key,[dy,dx]])=>{
      const dest=[at[0]+dy,at[1]+dx];
      return key==="."||canEnter(tile(dest))?[[dest,key]]:[];
    });
  }
  const visited=new Set();
  const queue=[[l.start,l.start,"",""]]; visited.add([l.start,l.start].join());
  for(let j=0;j<queue.length;j++) {
    const [g,p,record,deliver]=queue[j]; total++;
    if(tile(p)==="G") return [record,deliver];
    for(const [gn,gm] of neighbors(g,v=>".PabG".includes(v))) {
      const pressed=tile(gn);
      for(const [pn,pm] of neighbors(p,v=>".PGab".includes(v) || "AB".includes(v)&&v.toLowerCase()===pressed)) {
        const key=[gn,pn].join();
        if(!visited.has(key)) {visited.add(key);queue.push([gn,pn,record+gm,deliver+pm]);}
      }
    }
  }
}
for(const l of rooms) {
  const [t,d]=solve(l);
  assert.equal(d.length,l.beats);
  let s=[...t].reduce(cue,start(l));
  assert.equal(s.take.length,l.beats+1);
  s=cue(s,"lock");
  const before=[...d.slice(0,-1)].reduce(cue,s);
  assert.notEqual(before.phase,"won");
  let result=cue(before,d.at(-1));
  assert.equal(result.phase,"won");
  assert.equal(cue(result,"N"),result);
  assert.equal(cue(result,"retry").take,s.take);
  assert.equal(cue(result,"reset").take.length,1);
  let alone=cue(cue(start(l),"."),"lock");
  while(alone.phase==="deliver") alone=cue(alone,"E");
  assert.equal(alone.phase,"missed");
  console.log(l.name+": shortest delivery "+d.length+" beats ("+t+" / "+d+")");
}
let s=[..."NEE"].reduce(cue,start(rooms[0]));
assert.equal(cell(s.l,s.echo),"a");
s=cue(s,"lock");
s=[..."EEE"].reduce(cue,s);
assert.equal(cell(s.l,s.porter),"A");
assert.equal(cell(s.l,s.echo),"a");
assert.equal(cue(s,"E").phase,"won");
s=cue(cue(start(rooms[0]),"W"),"lock");
assert.equal(s.take.length,2);
assert.equal(cue(cue(s,"E"),"E").beat,2);
s=cue(cue(cue(s,"E"),"E"),"E");
assert.equal(s.blocked,"A");
assert.equal(s.beat,3);
assert.throws(()=>cue(s,"jump"),/Unknown/);
console.log(total+" joint positions examined before the three minimum-length wins.");

assert.equal(encodeTake(start(rooms[0])),"");
for (const bad of [null,true,{}, "", "SP2-1-NEE", "SP1-4-NEE", "SP1-1-", "SP1-1-N E E",
                   "SP1-1-NEEEE", "SP1-1-W", "SP1-1-ſ", "some HTML <script>", " ".repeat(65)])
  assert.equal(decodeTake(bad),null,String(bad));
assert.deepEqual(decodeTake("  sp1-1-nee ").take, [..."NEE"].reduce(cue,start(rooms[0])).take);
let seed=388, schemes=0;
const items="NESW.";
for (const l of rooms) for (let j=0; j<600; j++) {
  let s=start(l);
  for(let n=0;n<1+(j%l.beats);n++) {
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    s=cue(s,items[seed%items.length]);
  }
  const code=encodeTake(s), reopened=decodeTake(code), direct=cue(s,"lock");
  assert.deepEqual(reopened,direct);
  assert.equal(encodeTake(reopened),code);
  schemes++;
}
console.log(schemes+" ghost codes reopened with exactly the original position and timing.");
