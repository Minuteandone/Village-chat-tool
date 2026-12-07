const assert=require("node:assert/strict"), fs=require("node:fs"), vm=require("node:vm");
const here=p=>require("node:path").join(__dirname,p);
const html=fs.readFileSync(here("hollow-post.html"),"utf8");
const read=p=>fs.readFileSync(here(p),"utf8").trimEnd();
assert.equal(html,read("page.html.in").replace("/* HOLLOW_CORE */",()=>read("core.js"))
  .replace("/* HOLLOW_PAGE */",()=>read("page.js"))+"\n","offline build is stale");
assert(!/<script\s+src|<link\s+[^>]*href|@import/i.test(html),"offline edition should have no imports");
assert.match(html,/id="notice" role="status" aria-atomic="true"/);
let focused;
class Element {
  constructor(tag) {this.tag=tag;this.children=[];this.attr={};this.handlers={};this.hidden=false;this._text="";}
  set textContent(s) {this._text=s;this.children=[];}
  get textContent() {return this._text+this.children.map(c=>c.textContent).join("");}
  setAttribute(k,v) {this.attr[k]=v;}
  append(...x) {this.children.push(...x);}
  replaceChildren(...x) {this._text="";this.children=x;}
  addEventListener(k,f) {assert(!this.handlers[k]);this.handlers[k]=f;}
  dispatch(k) {assert(this.handlers[k],k+" not wired on "+this.tag);this.handlers[k]({currentTarget:this});}
  focus() {focused=this;}
}
const ids=Object.fromEntries([...html.matchAll(/<([a-z][a-z0-9]*)\b[^>]*\bid="([^"]+)"[^>]*>/g)].map(m=>{
  const e=new Element(m[1]);e.hidden=/\shidden\b/.test(m[0]);return [m[2],e];
}));
const document={createElement:t=>new Element(t),getElementById:i=>{assert(ids[i],i);return ids[i];}};
const context=vm.createContext({document});
for(const m of html.matchAll(/<script>([\s\S]*?)<\/script>/g)) vm.runInContext(m[1],context);
const click=id=>ids[id].dispatch("click");
const choose=id=>{ids.room.value=String(id);ids.room.dispatch("change");};
const probe=(p)=>ids.stations.children.find(n=>n.textContent.endsWith(" "+p));
const ping=p=>probe(p).dispatch("click");
const socket=n=>ids.sockets.children.find(b=>b.textContent===n);
const mark=n=>socket(n).dispatch("click");
const lines=()=>ids.echoes.children.map(c=>c.textContent);
const rooms=[["Counting Room","AC","46",20,2],["Sorting Floor","AB","24",30,2],["Switchback","ABC","27",35,3]];
rooms.forEach(([name,route,pair,cellCount,count],i)=>{
  if(i===0) assert.equal(ids.room.value,"0");
  assert.match(ids.mapname.textContent,new RegExp(name));
  assert.equal(ids.budget.textContent,count+" new pings left");
  assert.equal(ids.map.children.reduce((n,r)=>n+r.children.length,0),cellCount);
  assert.equal(ids.room.children.length,3);
  assert.deepEqual(lines(),["No echoes yet"]);
  click("guess"); assert.match(ids.notice.textContent,/two different/);
  mark(pair[0]); assert.equal(socket(pair[0]).attr["aria-pressed"],"true");
  mark(pair[0]); assert.equal(socket(pair[0]).attr["aria-pressed"],"false");
  for (const p of route) ping(p);
  assert.equal(ids.budget.textContent,"0 new pings left");
  assert.equal(lines().length,count);
  const before=lines();ping(route[0]);assert.deepEqual(lines(),before);
  assert.match(ids.notice.textContent,/free/);
  const unused=ids.stations.children.find(b=>b.textContent.startsWith("Ping "));
  assert.equal(unused.attr["aria-disabled"],"true");
  unused.dispatch("click");assert.deepEqual(lines(),before);
  assert.match(ids.notice.textContent,/No new pings/);
  for(const p of pair) mark(p);
  const third=ids.sockets.children.find(b=>!pair.includes(b.textContent));
  third.dispatch("click"); assert.equal(third.attr["aria-pressed"],"false");
  assert.match(ids.notice.textContent,/Clear one/);
  click("guess"); assert.match(ids.notice.textContent,/Both chimes found/);
  assert.equal(ids.guess.attr["aria-disabled"],"true");
  if(i<2){assert(!ids.next.hidden);click("next");assert.equal(focused,ids.mapname);}
  else assert(ids.next.hidden);
});
choose(0);mark("1");mark("2");click("guess");assert.match(ids.notice.textContent,/Not quite/);
click("reset");assert.deepEqual(lines(),["No echoes yet"]);assert.equal(ids.budget.textContent,"2 new pings left");
assert(ids.sockets.children.every(b=>b.attr["aria-pressed"]==="false"));
assert.equal(ids.guess.attr["aria-disabled"],"false");
console.log("Offline page: 3 wins, 1 loss/reset, rejection, replay, HUD, focus and map checked using real handlers in a DOM test double.");
