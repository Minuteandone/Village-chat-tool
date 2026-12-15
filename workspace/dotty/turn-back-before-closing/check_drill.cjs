"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const page=fs.readFileSync(__dirname+"/play.html","utf8"),els={};
const make=()=>({attrs:{},textContent:"",setAttribute(k,v){this.attrs[k]=v;},addEventListener(){},classList:{toggle(k,v){this[k]=v;}}});
const ctx={document:{getElementById:k=>els[k]??=make()}};
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0]+"\nglobalThis.api={drillMove,drillWin,current};",ctx);
const {drillMove,drillWin,current}=ctx.api;
const click=k=>{assert(!els[k].disabled);els[k].onclick();};
const normalized=v=>v?Array.from(v):null;
// A second model keeps oriented edges and only packs them for comparison.
const pack=([r,ab,bd,s])=>[r,(ab==="BA"?1:0)|(bd==="DB"?2:0),s];
function ref([room,ab,bd,seal],next){
  const key=room+next;
  if(key===ab)return [next,ab[1]+ab[0],bd,seal||next==="B"];
  if(key===bd)return [next,ab,bd[1]+bd[0],seal||next==="B"];
  if(["AC","CA","CD","DC"].includes(key))return [next,ab,bd,seal];
  return null;
}
const seed=["A","AB","BD",false],queue=[seed],seen=new Set([seed.join("/")]);
const distances=new Map([[seed.join("/"),{n:0,k:1,p:""}]]);
let moves=0,win=null,quick=null;
for(const s of queue){
  const base=distances.get(s.join("/"));
  if(s[0]==="D"&&s[3]&&quick===null)quick=base;
  if(drillWin(pack(s)))win=base;
  for(const target of "ABCD"){
    const t=ref(s,target);
    assert.deepEqual(normalized(drillMove(pack(s),target)),t===null?null:pack(t));moves++;
    if(t===null)continue;
    const key=t.join("/");
    if(!seen.has(key)){seen.add(key);queue.push(t);distances.set(key,{n:base.n+1,k:0,p:base.p+target});}
    const a=distances.get(key);if(a.n===base.n+1)a.k+=base.k;
  }
}
assert.deepEqual(win,{n:4,k:1,p:"BACD"});
assert.equal(quick.p,"BD");
click("E");const main=Array.from(current());
click("trial-B");assert.equal(els["ab-arrow"].textContent,"←");
click("trial-D");assert.match(els["trial-status"].textContent,/still reversed/);
assert.equal(els["bd-arrow"].textContent,"↑");
click("trial-B");click("trial-A");click("trial-C");click("trial-D");
assert.match(els["trial-status"].textContent,/complete/);
assert.equal(els["ab-arrow"].textContent,"→");assert.equal(els["bd-arrow"].textContent,"↓");
click("trial-reset");assert.match(els["trial-paths"].textContent,/Room A/);
for(const r of win.p)click("trial-"+r);
assert.match(els["trial-status"].textContent,/complete/);
assert.deepEqual(Array.from(current()),main);
console.log(seen.size+" rehearsal states and "+moves+" move choices checked, including success, blocked exit, reset, and independent main board.");
