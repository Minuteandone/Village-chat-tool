"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { execFileSync } = require("node:child_process");

const html=fs.readFileSync(path.join(__dirname,"play.html"),"utf8");
assert.equal(execFileSync(process.execPath,[path.join(__dirname,"render.cjs")],{encoding:"utf8"}),html);
assert.doesNotMatch(html,/<script\s+src|<link\s|\bfetch\(|\bXMLHttpRequest\b/i);
function el(){
  return {children:[],attrs:{},actions:{},disabled:false,
    setAttribute(k,v){this.attrs[k]=v},
    append(...a){this.children.push(...a)},
    addEventListener(k,fn){this.actions[k]=fn},
    click(){if(!this.disabled)this.actions.click()},
  };
}
const ids=new Map([...html.matchAll(/id="([^"]+)"/g)].map(([,id])=>[id,el()]));
const $=id=>ids.get(id);
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document:{createElement:el,getElementById:$}});
const labels=["bell","compass","key","shell","spool"], objects=$("objects").children;
const d=$("drawers").children, slips=$("slips").children;
const choose=n=>objects[labels.indexOf(n)].click();
const message=()=>$("status").textContent;
assert.equal(objects.length,5); assert.equal(d.length,5); assert.equal(slips.length,7);
$("check").click(); assert.match(message(),/Fill all/);
d[0].click(); assert.match(message(),/Choose an object/);
choose("key"); d[0].click();
choose("shell"); d[1].click();
d[1].click(); d[0].click();
assert.equal(d[0].attrs["aria-label"],"Drawer 1, Shell");
assert.equal(d[1].attrs["aria-label"],"Drawer 2, Key");
d[0].click(); $("return").click();
assert.equal(d[0].attrs["aria-label"],"Drawer 1, Empty");
assert.equal($("return").disabled,true);
choose("bell"); d[1].click();
assert.equal(objects[2].attrs["aria-label"],"Key, in tray");
$("reset").click();
for(let i=0;i<5;i++) assert.equal(d[i].attrs["aria-label"],"Drawer "+(i+1)+", Empty");

function* perms(rest,path=[]){
  if(!rest.length){yield path;return;}
  for(const n of rest) yield* perms(rest.filter(x=>x!==n),[...path,n]);
}
// Independent reference: express the printed relationships as positions.
function reference(key,shell,bell,spool,compass){
  return [spool<key,compass<bell,key<compass,bell<key,
    Math.abs(shell-bell)===1,compass+1===spool,Math.abs(bell-spool)===1]
    .flatMap((valid,i)=>valid?[]:[i+1]);
}
let checks=0, wins=[];
for(const order of perms(labels)){
  $("reset").click();
  for(const [i,n] of order.entries()){choose(n);d[i].click();}
  $("check").click();assert.match(message(),/Mark the slip/);
  const wrong=reference(...["key","shell","bell","spool","compass"].map(n=>order.indexOf(n)));
  for(const [i,step] of slips.entries()){
    step.click();
    assert.equal(step.attrs["aria-pressed"],"true");
    assert.equal(slips.filter(s=>s.attrs["aria-pressed"]==="true").length,1);
    $("check").click();checks++;
    if(wrong.length===1&&wrong[0]===i+1){
      assert.match(message(),/Cabinet restored/); wins.push([order,i+1]);
    } else if(wrong.length===1) assert.match(message(),/look again at the slip number/);
    else assert.equal(message(),"That arrangement contradicts "+wrong.length+" slips, not one.");
  }
}
assert.equal(checks,840);
assert.deepEqual(wins,[[["compass","spool","bell","shell","key"],3]]);
slips[6].click(); assert.match(message(),/No slip selected/);
console.log("All 840 drawer/suspect guesses checked through board handlers. Move, swap, replace, return and reset passed.");
