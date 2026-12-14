"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs"),vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const html=fs.readFileSync("desk.html","utf8");
class El{
  constructor(){this.events={};this.textContent="";}
  addEventListener(name,fn){this.events[name]=fn;}
  replaceChildren(...kids){this.children=kids;}
}
const els=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(([,id])=>[id,new El()]));
els.query.value=html.match(/<textarea[^>]*>([^<]*)<\/textarea>/)[1];
els.window.value="13";
const context=vm.createContext({document:{getElementById:id=>els[id],createElement:()=>new El()}});
vm.runInContext(html.split("<script>")[1].split("</script>")[0],context);
const raw=execFileSync(process.argv[2]||"python3",["-B","-c",`
import json
from ticket import fit, probe, training, tokenize
rows=training()
idx=fit(rows)
queries=[r[:i] for r in rows for i in range(len(r)+1)]
queries.extend(tokenize(s) for s in (
    "OAK ticket lingers beside the empty bench until the bell rings then turn!",
    "ash ticket waits beside the empty bench until the bell rings then TURN",
    "reverse the arrow!", "⌛", "turn"
))
out=[]
for q in queries:
 for w in range(14):
  suffix, _, matches=probe(idx,q,w)
  out.append((q,w,suffix,matches))
print(json.dumps(out))
`],{encoding:"utf8",maxBuffer:4*1024*1024});
const cases=JSON.parse(raw);
const predict=vm.runInContext("(q,n)=>JSON.stringify(probe(q,n))",context);
for(const [words,n,suffix,entries] of cases){
  assert.deepEqual(JSON.parse(predict(words,n)),{suffix,entries,limit:Math.min(words.length,n)});
}
assert.equal(els.result.textContent,"east 1/1");
els.window.value="12";els.window.events.input();
assert.equal(els.older.textContent,"oak");
assert.equal(els.dropped.textContent,"None");
assert.equal(els.result.textContent,"east 1/2 · west 1/2");
els.window.value="13";els.window.events.input();
els.ash.events.click();
assert.equal(els.result.textContent,"west 1/1");
els.new.events.click();
assert.equal(els.result.textContent,"east 2/4 · west 2/4");
assert.equal(els.dropped.textContent,"oak ticket lingers");
assert.match(els.receipt.children[0].textContent,/line 1, word 14; line 3, word 14/);
els.query.value="<img src=x onerror=alert(1)>";els.query.events.input();
assert.equal(els.suffix.textContent,"None; counting all training words.");
assert.equal(els.training.children.length,4);
console.log(`Ticket desk: ${cases.length} Python comparisons, three presets, context changes and editable query passed.`);
