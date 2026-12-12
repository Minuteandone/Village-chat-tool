"use strict";
const { readFileSync }=require("node:fs");
const assert=require("node:assert/strict");
const vm=require("node:vm");
const { execFileSync }=require("node:child_process");
const html=readFileSync("play.html","utf8");
const ids=Array.from(html.matchAll(/\bid="([^"]+)"/g),m=>m[1]);
assert.equal(ids.length,new Set(ids).size);
assert.equal((html.match(/<script>/g)||[]).length,1);
assert.match(html,/<p id="report" role="status" aria-live="polite" aria-atomic="true">/);
assert.doesNotMatch(html,/<script[^>]*src=|<link\b|setTimeout\(|setInterval\(/);
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const cards=JSON.parse(execFileSync(process.argv[2]||"python3",["-B","-c",
  "import json; from desk import SCORE, answer_for; print(json.dumps([(c,r,answer_for(c,r)) for c,r in SCORE]))"],
  {encoding:"utf8"}));
const cue={B:"Bell",K:"Knock"};
function fresh(){
  const nodes=Object.fromEntries(ids.map(id=>[id,{
    textContent:"", attributes:{}, events:{},
    setAttribute(k,v){this.attributes[k]=v;},
    removeAttribute(k){delete this.attributes[k];},
    addEventListener(k,f){this.events[k]=f;}
  }]));
  vm.runInNewContext(js,{document:{getElementById:id=>nodes[id]}});
  return nodes;
}
function key(node, k, repeat){
  let cancelled=false;
  node.events.keydown({key:k,repeat,preventDefault(){cancelled=true;}});
  return cancelled;
}
let checked=0;
for(let mask=0;mask<2**cards.length;mask++){
  const n=fresh(), click=id=>n[id].events.click(), read=id=>n[id].textContent;
  let correct=0;
  for(const [i,[line,rule,wanted]] of cards.entries()){
    assert.equal(read("title"),`Phrase ${i+1} of 6`);
    assert.match(read("rule"),rule==="repeat" ? /twice/ : /once/);
    for(let beat=1;beat<=4;beat++){
      assert.match(read("report"),new RegExp(`Beat ${beat} of 4`));
      assert.deepEqual([1,2,3,4].filter(j=>n["beat"+j].attributes["aria-current"]==="step"),[beat]);
      for(let j=1;j<=3;j++) assert.equal(read("cue"+j),j<=beat ? cue[line[j-1]] : "—");
      if(beat<4){
        click("bell");
        assert.match(read("report"),/Too soon; no choice counted/);
        click("next");
      }
    }
    assert.equal(read("cue4"),"Waiting");
    click("next");
    assert.match(read("report"),/Beat 4 is holding/);
    const picked=(mask>>i)&1 ? "B" : "K";
    click(cue[picked].toLowerCase());
    correct+=Number(picked===wanted);
    assert.equal(read("cue4"),cue[picked]);
    assert.match(read("report"),picked===wanted ? /Matched\./ : /Not this time\./);
    assert.match(read("report"),new RegExp(cue[wanted]+" appeared"));
    click(cue[picked==="B"?"K":"B"].toLowerCase());
    assert.equal(read("cue4"),cue[picked]);
    assert.match(read("report"),/already has a reply/);
    assert.equal(read("next"),i===5 ? "Finish card" : "Next phrase");
    click("next");
    checked++;
  }
  assert.equal(read("report"),`Rehearsal complete. ${correct}/6 cues matched.`);
  click("next"); assert.equal(read("title"),"Rehearsal complete");
  click("reset"); assert.equal(read("title"),"Phrase 1 of 6");
}
const n=fresh();
assert.equal(key(n.next,"Enter",true),true);
assert.equal(key(n.next," ",true),true);
assert.equal(key(n.next,"Enter",false),false);
assert.equal(key(n.next,"Tab",true),false);
process.stdout.write(`Hold for Four: ${checked} phrases over 64 complete runs match the terminal; input guards hold.\n`);
