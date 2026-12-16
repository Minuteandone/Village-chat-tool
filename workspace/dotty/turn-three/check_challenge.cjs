"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const {execFileSync}=require("node:child_process");
const html=fs.readFileSync("challenge.html","utf8"), data=html.match(/<script id="cases" type="application\/json">(.*?)<\/script>/)[1];
const expected=JSON.parse(execFileSync(process.argv[2]||"python",["-B","-c",`
from check_tray import distances_from_goal,NAME
import json
def as_text(t):
    return ''.join(NAME[abs(c)-1] if c>0 else NAME[abs(c)-1].lower() for c in t)
print(json.dumps({as_text(p):d for p,d in distances_from_goal().items()}))
`],{encoding:"utf8"}));
const els={cases:{textContent:data}};
const get=id=>els[id]??={innerHTML:"",textContent:"",attrs:{},events:{},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this.events[k]=f}};
const ctx=vm.createContext({document:{getElementById:get}});
vm.runInContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],ctx);
const classify=vm.runInContext("parity",ctx);
function* permutations(s){if(!s){yield "";return}for(let i=0;i<s.length;i++)
 for(const tail of permutations(s.slice(0,i)+s.slice(i+1)))yield s[i]+tail}
let n=0;
for(const p of permutations("ABCDE"))for(let bits=0;bits<32;bits++){
 const word=[...p].map((c,i)=>bits&(1<<i)?c.toLowerCase():c).join("");
 assert.equal(classify(word).possible,Object.hasOwn(expected,word));
 n++;
}
assert.equal(n,3840);
const cases=JSON.parse(data);
const click=id=>get(id).events.click();
function step(s,m){
 const flip=c=>c===c.toLowerCase()?c.toUpperCase():c.toLowerCase();
 if(m==="L")return s.slice(1)+s[0];
 if(m==="R")return s.at(-1)+s.slice(0,-1);
 assert.equal(m,"F");return [...s.slice(0,3)].reverse().map(flip).join("")+s.slice(3);
}
assert.equal(get("app").hidden,false);
for(const correctFirst of [true,false]){
 click("restart");
 click("prev");assert.match(get("case").textContent,/Tray 1 of 6/);
 for(const [i,c] of cases.entries()){
  assert.match(get("case").textContent,new RegExp("Tray "+(i+1)+" of 6"));
  assert(get("explain").hidden);
  const poss=Object.hasOwn(expected,c.state),guess=correctFirst?poss:!poss;
  click(guess?"yes":"no");
  assert(!get("explain").hidden);
  const answer=get("result").textContent;
  assert(answer.startsWith(correctFirst?"Correct.":"Not quite."));
  assert(answer.includes(poss?"Can be sorted.":"Impossible."));
  assert.equal(get("route-line").hidden,!poss);
  if(poss){
   assert.equal(c.route.length,expected[c.state]);
   assert.equal([...c.route].reduce(step,c.state),"ABCDE");
   assert.equal(get("route").textContent,c.route.split("").join(" "));
  }else assert.equal(get("route").textContent,"");
  const count=classify(c.state);
  assert(answer.includes("Out-of-order pairs: "+count.pairs.length));
  assert(answer.includes("Backs: "+count.backs));
  click(guess?"no":"yes");assert.equal(get("result").textContent,answer);
  click("next");
 }
 assert.match(get("case").textContent,/Tray 6 of 6.*Guessed 6 of 6/);
 click("prev");assert(!get("explain").hidden);
}
click("restart");assert.match(get("case").textContent,/Guessed 0 of 6/);
assert(get("explain").hidden);
console.log("All 3,840 parity classifications match the independent move graph. Six cards, twelve guesses, three shortest route witnesses, return and reset checked.");
