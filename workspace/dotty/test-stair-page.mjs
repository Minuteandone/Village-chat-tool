import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {runInNewContext} from "node:vm";
import {execFileSync} from "node:child_process";
const file=name=>fileURLToPath(new URL(name,import.meta.url));
const html=readFileSync(file("stair-that-waits.html"),"utf8");
assert.equal(execFileSync(process.execPath,[file("build-stair-page.mjs")],{encoding:"utf8"}),html);
const data=[...html.matchAll(/<section class="scene" id="([a-z-]+)">([\s\S]*?)<\/section>/g)];
const rooms=data.map(([,id,section])=>({
  id,hidden:false,edges:[...section.matchAll(/href="#([^"]+)"/g)].map(m=>m[1]),
  ending:section.includes("<em>Ending:"),
  querySelector:()=>({focus(){focus=id;}}),scrollIntoView(){scroll=id;}
}));
let change,focus,scroll;
const location={hash:""};
const window={addEventListener(name,fn){assert.equal(name,"hashchange");change=fn;}};
runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{
  document:{querySelectorAll(){return rooms;}},location,window});
const shown=()=>rooms.filter(r=>!r.hidden).map(r=>r.id);
const first="service-landing";
assert.deepEqual(shown(),[first]);
assert.equal(focus,undefined);
const visit=id=>{
  location.hash="#"+id;
  change();
  assert.deepEqual(shown(),[id]);
  assert.equal(focus,id);
  assert.equal(scroll,id);
};
const seen=new Set(),routes=[];
function walk(id,path=[]){
  visit(id);
  seen.add(id);
  const r=rooms.find(r=>r.id===id);
  if(r.ending){
    routes.push([...path,id]);
    assert.deepEqual(r.edges,[first]);
    visit(first);
    return;
  }
  for(const next of r.edges)if(![...path,id].includes(next)){walk(next,[...path,id]);visit(id);}
}
walk(first);
assert.equal(seen.size,7);
assert.equal(routes.length,4);
assert.equal(new Set(routes.map(path=>path.at(-1))).size,3);
location.hash="#not-a-room";
change();
assert.deepEqual(shown(),[first]);
assert.doesNotMatch(html,/\b(?:src|href)="(?:https?:|\/\/)|@import/);
console.log("Seven scenes, four non-looping routes to three endings, focus, return and exact rebuild passed.");
