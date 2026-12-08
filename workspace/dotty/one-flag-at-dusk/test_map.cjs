"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
const html=fs.readFileSync(path.join(__dirname,"harbor.html"),"utf8");
class Node {
  constructor(tag){this.tag=tag;this.children=[];this.a={};this.callbacks={};this.value="0";}
  replaceChildren(){this.children=[];}
  appendChild(n){this.children.push(n);}
  setAttribute(k,v){this.a[k]=String(v);}
  addEventListener(k,fn){this.callbacks[k]=fn;}
  event(k){if(!this.disabled)this.callbacks[k]();}
  focus(){document.activeElement=this;}
}
const ids=["room","reset","dispatch","outcome","map","keys","docks","receiver","signal","guesses","receive-feedback","next-flag"];
const n=Object.fromEntries(ids.map(x=>[x,new Node(x)]));
const document={getElementById:id=>n[id],createElement:t=>new Node(t),createElementNS:(_,t)=>new Node(t)};
const script=html.match(/<script>([\s\S]+)<\/script>/)[1];
const roomData=vm.runInNewContext(script+"\n JSON.stringify(ROOMS);",{document});
const rooms=JSON.parse(roomData);
assert.deepEqual(rooms.map(r=>r.flags),[2,3,4]);
const labels=["Stripe","Dot","Cross","Wave"];
let checks=0, deliveries=0;
for(const [i,r] of rooms.entries()){
  n.room.value=String(i);n.room.event("change");
  assert.equal(n.keys.children.length,r.seals.length);
  assert.equal(n.docks.children.length,r.docks.length);
  n.dispatch.event("click");
  assert.match(n.outcome.textContent,/Still needs a flag/);
  assert.equal(n.receiver.hidden,true);
  let wins=0;
  for(let j=0;j<r.flags**r.seals.length;j++){
    const ds=j.toString(r.flags).padStart(r.seals.length,"0").split("").map(Number);
    n.reset.event("click");
    assert.match(n.keys.children[0].a["aria-label"],/No flag/);
    for(const [k,v] of ds.entries())
      for(let tap=0;tap<=v;tap++) n.keys.children[k].event("click");
    const flags=Object.fromEntries(r.seals.map((s,k)=>[s,ds[k]]));
    const first=r.docks.findIndex(([,ss])=>flags[ss[0]]===flags[ss[1]]);
    n.dispatch.event("click");
    if(first<0){
      assert.match(n.outcome.textContent,/Dispatch cleared/);
      assert.equal(n.receiver.hidden,false);
      wins++;
      if(wins===1){
        const total=r.docks.length*2;
        for(let j=0;j<total;j++){
          const [name,pair]=r.docks[j%r.docks.length];
          const side=Math.floor(j/r.docks.length);
          assert.equal(document.activeElement,n.signal);
          assert.equal(n.signal.textContent,"Flag "+(j+1)+" of "+total+" · "+name+" sees "+labels[flags[pair[side]]]+". Which seal was sent?");
          assert.deepEqual(n.guesses.children.map(b=>b.textContent),Array.from(pair).map(s=>"Seal "+s));
          assert.equal(n["next-flag"].disabled,true);
          n["next-flag"].event("click");
          n.guesses.children[1-side].event("click");
          assert.match(n["receive-feedback"].textContent,/Not that seal/);
          assert.equal(n["next-flag"].disabled,true);
          n.guesses.children[side].event("click");
          assert(n["receive-feedback"].textContent.startsWith("Correct. "+name+" received seal "+pair[side]+"."));
          assert.equal(n["next-flag"].disabled,false);
          if(j===total-1)assert.match(n["receive-feedback"].textContent,/every delivery/);
          n["next-flag"].event("click");
          deliveries++;
        }
        assert.match(n.signal.textContent,/^Flag 1 of/);
        const old=n.guesses.children[0];
        n.keys.children[0].event("click");
        assert.equal(n.receiver.hidden,true);
        old.event("click");
        assert.equal(n["receive-feedback"].textContent,"");
        assert.equal(n["next-flag"].disabled,true);
        for(let k=1;k<r.flags;k++)n.keys.children[0].event("click");
        n.dispatch.event("click");
        assert.match(n.signal.textContent,/^Flag 1 of/);
      }
    } else {
      assert(n.outcome.textContent.startsWith(r.docks[first][0]+" got "));
      assert.equal(n.receiver.hidden,true);
    }
    r.docks.forEach(([name,ss],k)=>{
      const same=flags[ss[0]]===flags[ss[1]];
      assert.equal(n.map.children[k].a.class,same?"line conflict":"line ready");
      assert.equal(n.docks.children[k].a.class,same?"conflict":"ready");
      assert(n.docks.children[k].textContent.startsWith(name));
    });
    checks++;
  }
  assert.equal(wins,[2,30,120][i]);
}
assert.equal(deliveries,42);
console.log(deliveries+" flag deliveries played, including wrong guesses and retries.");
console.log(checks+" codebooks exercised through the board’s event handlers; all dock and map states agreed.");
