"use strict";
const assert=require("node:assert/strict"), fs=require("node:fs"), vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const page=fs.readFileSync("play.html","utf8");
const py=process.argv[2]||"python";
const expected=JSON.parse(execFileSync(py,["-B","-c",`import json,bell
print(json.dumps({"tapes":bell.TAPES,"seal":bell.SEAL,"lamp":bell.LAMP,"fits":[[d,s,z,bell.fit(d,s,z)] for z in [False,True,"lamp"] for d in range(-5,6) for s in range(-5,6)]}))`],{encoding:"utf8"}));
assert.match(page,/<p id="proofs" role="status" aria-atomic="true"><\/p>/);
const elements=new Map();
let active=null;
const context=vm.createContext({document:{getElementById(id){
 if(!elements.has(id))elements.set(id,{value:"",text:"",writes:0,innerHTML:"",blocked:false,events:{},
   get disabled(){return this.blocked},
   set disabled(v){this.blocked=v;if(v&&active===id)active=null},
   get textContent(){return this.text},
   set textContent(v){this.text=v;this.writes++},
   focus(){assert.equal(this.disabled,false,"must not focus a disabled control");active=id},
   addEventListener(k,f){this.events[k]=f}});

 return elements.get(id);
}}});
vm.runInContext(page.match(/<script>([\s\S]*?)<\/script>/)[1],context);
const run=s=>JSON.parse(vm.runInContext("JSON.stringify("+s+")",context));
assert.deepEqual(run("tapes"),expected.tapes);
assert.deepEqual(run("sealTape"),expected.seal);
assert.deepEqual(run("lampTape"),expected.lamp);
for(const [d,s,z,t] of expected.fits){
 const actual=run(`inspect(${d},${s},${JSON.stringify(z)})`);
 assert.deepEqual(actual.reasons.length?null:actual.timeline,t);
}
const get=id=>elements.get(id), set=(id,n)=>{get(id).value=String(n);get(id).events.change()};
const click=id=>{assert.equal(get(id).disabled,false);get(id).focus();get(id).events.click()};
assert.equal(get("seal").disabled,true);
assert.doesNotMatch(get("rows").innerHTML,/Shelf<\/td><td>Bell/);
set("desk",2); assert.match(get("status").textContent,/Pencil first/);
click("save"); assert.equal(get("save").disabled,true); assert.equal(active,"shelf");
set("shelf",1); assert.match(get("status").textContent,/same minute/);
set("shelf",2); assert.match(get("status").textContent,/Note first/);
click("save"); assert.equal(get("seal").disabled,false); assert.equal(active,"seal");
click("seal"); assert.equal(active,"shelf"); assert.match(get("rows").innerHTML,/Shelf<\/td><td>Bell rang/);
assert.match(get("status").textContent,/All four tapes agree/); assert.equal(get("save").disabled,true);
set("shelf",0); assert.match(get("status").textContent,/bell stamps do not line up/);
click("reset"); assert.equal(get("seal").disabled,true); assert.equal(get("desk").value,"0"); assert.doesNotMatch(get("rows").innerHTML,/Shelf<\/td><td>Bell/);
set("kind","lamp"); set("desk",2);set("shelf",0);click("save");
set("shelf",2);click("save");click("seal");
assert.match(get("rows").innerHTML,/Tower<\/td><td>Lamp lit/);
assert.doesNotMatch(get("proofs").textContent,/Both orders still fit/);
click("save");assert.equal(active,"shelf");set("shelf",0);
const before=get("proofs").writes; click("save");
assert.equal(active,"shelf"); assert.equal(get("proofs").writes,before+1);
assert.match(get("proofs").textContent,/Both orders still fit/);
set("shelf",1);set("shelf",2);assert.equal(get("proofs").writes,before+1);
set("kind","bell");assert.doesNotMatch(get("rows").innerHTML,/Lamp lit/);
assert.equal(get("seal").disabled,true);
console.log("363 clock alignments and both simulated envelopes checked, including witnesses after the lamp seal");
