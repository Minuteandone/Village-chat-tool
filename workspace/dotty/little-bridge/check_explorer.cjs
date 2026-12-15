"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict"),{createHash}=require("node:crypto");
const {execFileSync}=require("node:child_process");
const page=fs.readFileSync(__dirname+"/explore.html","utf8"),nodes={};
const element=()=>({children:[],attrs:{},textContent:"",append(x){this.children.push(x);},replaceChildren(){this.children=[];},setAttribute(k,v){this.attrs[k]=String(v);}});
const ctx={document:{getElementById:k=>nodes[k]??=element(),createElement:element}};
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0]+
 "\n;globalThis.api={DATA,path,infer,reflected,boards:()=>[reference,working]};",ctx);
const {DATA,path,infer,reflected,boards}=ctx.api;
const py=`
import math, json, hashlib
from pathlib import Path
W,b,v,c=json.loads(Path("model.json").read_text())["weights"]
out=bytearray()
for m in range(65536):
    roots=list(range(18))
    def root(i):
        while roots[i]!=i:i=roots[i]
        return i
    active=[i for i in range(16) if m&(1<<i)]
    for i in active:
        for n in (i-4,i-1 if i%4 else -1):
            if n>=0 and m&(1<<n):roots[root(i)]=root(n)
        if i%4==0:roots[root(i)]=root(16)
        if i%4==3:roots[root(i)]=root(17)
    truth=root(16)==root(17)
    score=c[0]+sum(v[j]*math.tanh(b[j]+sum(W[i][j] for i in active)) for j in range(len(b)))
    out.append(2*truth+(score>=0))
print(hashlib.sha256(out).hexdigest())
`;
const bytes=Buffer.alloc(65536);
for(let m=0;m<65536;m++){
  const p=path(m),n=reflected(m);
  assert.equal(reflected(n),m);
  if(p.length){
    assert.equal(p[0]%4,0);assert.equal(p.at(-1)%4,3);
    assert.equal(new Set(p).size,p.length);
    for(const [i,x] of p.entries()){
      assert(m&(1<<x));
      if(i){const y=p[i-1];assert(Math.abs((x>>2)-(y>>2))+Math.abs(x%4-y%4)===1);}
    }
  }
  bytes[m]=2*Number(p.length>0)+Number(infer(m)>=0);
}
assert.equal(createHash("sha256").update(bytes).digest("hex"),
             execFileSync(process.argv[2]||"python3",["-B","-c",py],{cwd:__dirname,encoding:"utf8"}).trim());
const click=k=>nodes[k].onclick();
function state(a,b){
  assert.deepEqual(Array.from(boards()),[a,b]);
  const expected=(x)=>[path(x).length?"Bridge":"No bridge",infer(x)>=0?"Bridge":"No bridge",infer(x).toFixed(3)];
  for(const [grid,result,m] of [["ref-grid","ref-result",a],["work-grid","work-result",b]]){
    assert.deepEqual(nodes[result].children.map(c=>c.children[0].textContent),expected(m));
    nodes[grid].children.forEach((t,i)=>{
      assert.equal(t.textContent,path(m).includes(i)?"◆":m&(1<<i)?"●":"");
      if(grid==="work-grid")assert.equal(t.attrs["aria-pressed"],String(Boolean(m&(1<<i))));
    });
  }
}
for(const [k,e] of Object.entries(DATA.examples)){
  click("preset-"+k);state(e.a,e.a);
  click("apply");state(e.a,e.b);
  for(const [i,x] of [e.a,e.b].entries()){
    assert.equal(path(x).length>0,e.truth[i]);assert(Math.abs(infer(x)-e.logits[i])<1e-10);
  }
  click("reset");state(e.a,e.a);
}
click("preset-mirror");click("mirror");state(DATA.examples.mirror.a,DATA.examples.mirror.b);
const ex=DATA.examples.add_to_true_bridge;
click("preset-add_to_true_bridge");
nodes["work-grid"].children[10].onclick();state(ex.a,ex.b);
assert.match(nodes["work-result"].children[1].children[0].className,/miss/);
console.log("All 65,536 browser labels and guesses agreed with Python. Paths, three presets, mirror, reset and tile edit checked.");
