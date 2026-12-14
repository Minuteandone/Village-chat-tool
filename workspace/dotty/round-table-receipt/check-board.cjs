"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const vm=require("node:vm");
const elements=Object.fromEntries(["desk","result","Pair","Change",..."ABCDEF"].map(id=>[id,{value:"",textContent:"",handlers:{},addEventListener(name,fn){this.handlers[name]=fn;}}]));
const html=fs.readFileSync(__dirname+"/play.html","utf8");
const script=html.match(/<script>([\s\S]+)<\/script>/)[1];
const sandbox=vm.createContext({document:{getElementById:id=>elements[id]}});
vm.runInContext(script,sandbox);
const check=vm.runInContext("evaluate",sandbox);
const receipt=[4,5,7,10,9,6];
const wins=[];
const walk=(order=[])=>{
 if(order.length<6){for(let i=1;i<=6;i++)if(!order.includes(i))walk([...order,i]);return;}
 const actual=[order[0]+order[1],order[1]+order[2],order[2]+order[3],order[3]+order[4],order[4]+order[5],order[5]+order[0]];
 for(let pair=0;pair<6;pair++) for(const delta of [-1,1]){
  const changed=receipt.slice();changed[pair]+=delta;
  const i=actual.findIndex((n,j)=>n!==changed[j]);
  const verdict=check(order,pair,delta);
  if(i===-1){assert.equal(verdict.state,"win");assert.equal(verdict.total,actual[pair]);wins.push([order,pair,delta]);}
  else {assert.equal(verdict.state,"mismatch");assert.equal(verdict.pair,i);}
 }
};
walk();
assert.deepEqual(wins,[[[1,3,2,6,4,5],2,1]]);
let handled=0;
const submit=()=>elements.desk.handlers.submit({preventDefault(){handled++;}});
submit();assert.match(elements.result.textContent,/fill all six/);
elements.Pair.value="2";elements.Change.value="1";
for(const id of "ABCDEF") elements[id].value="1";
submit();assert.match(elements.result.textContent,/used once/);
for(const [i,id] of [..."ABCDEF"].entries()) elements[id].value=String(wins[0][0][i]);
elements.Change.value="-1";submit();assert.match(elements.result.textContent,/Check C\+D/);
elements.Change.value="1";elements.desk.handlers.change();assert.equal(elements.result.textContent,"");
submit();assert.match(elements.result.textContent,/C\+D now reads 8/);
elements.desk.handlers.reset();assert.equal(elements.result.textContent,"");
assert.equal(handled,4);
console.log("8,640 filled desks match direct pair sums; submit, edit and reset handlers passed.");
