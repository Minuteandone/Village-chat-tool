const assert=require("node:assert/strict"), fs=require("node:fs"), vm=require("node:vm");
const here=p=>require("node:path").join(__dirname,p);
const read=p=>fs.readFileSync(here(p),"utf8").trimEnd();
const html=fs.readFileSync(here("second-porter.html"),"utf8");
assert.equal(html,read("page.html.in").replace("/* ENGINE */",()=>read("engine.js"))
  .replace("/* PAGE */",()=>read("page.js"))+"\n");
assert(!/<script\s+src|<link\s+[^>]*href|@import/i.test(html));
assert.match(html,/prefers-reduced-motion:reduce/);
assert.match(html,/id="notice" role="status"/);
let focused;
class Elem {
  constructor(tag) {this.tagName=tag.toUpperCase();this.children=[];this.a={};this.f={};this.raw="";
    this.style={setProperty(k,v){this[k]=v;}};}
  set textContent(v){this.raw=v;this.children=[];}
  get textContent(){return this.raw+this.children.map(c=>c.textContent).join("");}
  setAttribute(k,v){this.a[k]=v;}
  append(...x){this.children.push(...x);}
  replaceChildren(...x){this.raw="";this.children=x;}
  addEventListener(k,v){assert(!this.f[k]);this.f[k]=v;}
  fire(k,e={}){assert(this.f[k]);this.f[k]({currentTarget:this,...e});}
  focus(){focused=this;}
  select(){this.selected=true;}
}
const ids=Object.fromEntries([...html.matchAll(/<([a-z][a-z0-9]*)\b[^>]*\bid="([^"]+)"[^>]*>/g)]
  .map(m=>[m[2],new Elem(m[1])]));
const document=Object.assign(new Elem("document"),{createElement:t=>new Elem(t),getElementById:i=>{assert(ids[i]);return ids[i];}});
const context=vm.createContext({document});
for(const m of html.matchAll(/<script>([\s\S]*?)<\/script>/g))vm.runInContext(m[1],context);
const click=id=>ids[id].fire("click");
const series=script=>[...script].forEach(m=>click(m==="."?"wait":"move"+m));
function key(key,target,extra={}) {
  let handled=false;
  document.fire("keydown",{key,target,preventDefault:()=>{handled=true;},...extra});
  return handled;
}
assert.equal(ids.stage.a["data-phase"],"record");
assert.match(ids["actor-text"].textContent,/Ghost: row 3, column 2.*Porter: not on the floor yet/);
assert.match(ids.map.textContent,/P E/);
assert(!key("ArrowUp",ids.room));
assert(!key("ArrowUp",ids.stage,{repeat:true}));
assert(!key(" ",ids.lock));
assert.equal(ids.counts.textContent,"0 / 4 beats");
assert(key("ArrowUp",ids.stage));
assert.equal(ids.counts.textContent,"1 / 4 beats");
series("EE");assert.equal(ids.track.children[2].a["aria-label"],"Beat 3: plate A");
click("lock");assert.equal(ids.counts.textContent,"0 / 4 beats");
assert.equal(ids.stage.a["data-with-porter"],"true");
assert.match(ids["actor-text"].textContent,/Ghost: row 3, column 2.*Porter: row 3, column 2/);
assert.match(ids.map.textContent,/P &/);
assert.equal(ids.track.children[3].a["aria-label"],"Beat 4: plate A");
series("EE");assert.match(ids.nextbeat.textContent,/shutter A opens/);
series("E");assert(ids.tiles.children.some(e=>e.a["data-tile"]==="A"&&e.a["data-open"]==="true"));
assert.notEqual(ids.ghost.style.top,ids.porter.style.top);
assert.match(ids["actor-text"].textContent,/Ghost: row 2, column 4 \(plate A\).*Porter: row 3, column 5 \(shutter A, open\)/);
assert.match(ids.map.textContent,/a E/);
assert.match(ids.map.textContent,/A\+@/);
series("E");assert.match(ids.notice.textContent,/delivered on beat 4/);
click("next");assert.equal(focused,ids.room);
for(const [i,t,d] of [[1,"NNEEEEW","EE.EEEE"],[2,"NNEEEEEWWWE","EE.EE.EE.EE"]]) {
 assert.equal(ids.room.value,String(i));
 series(t);click("lock");series(d);assert.match(ids.notice.textContent,/Parcel delivered/);
 if(i===1)click("next");else assert(ids.next.hidden);
}
ids.room.value="0";ids.room.fire("change");
series(".");click("lock");series("EEEE");
assert.match(ids.notice.textContent,/Out of beats.*Blocked by shutter A/);
click("retry");assert.equal(ids.stage.a["data-phase"],"deliver");
assert.equal(ids.counts.textContent,"0 / 4 beats");
click("reset");assert.equal(ids.stage.a["data-phase"],"record");
assert.equal(ids.track.children[0].a["aria-label"],"Beat 1: not recorded");
console.log("Standalone UI: keyboard and buttons, all rooms, movement coordinates, live shutters, beat hints, lock, retry and erase.");

ids.takeIn.value="SP1-2-NNEEEEW";
click("loadTake");assert.equal(ids.room.value,"1");
assert.equal(ids.stage.a["data-phase"],"deliver");
assert.equal(ids.takeOut.value,"SP1-2-NNEEEEW");
assert.equal(ids.takeIn.value,"");
click("selectTake");assert.equal(focused,ids.takeOut);assert(ids.takeOut.selected);
series("EE");
const unchanged=ids.counts.textContent, beforeMap=ids.map.textContent;
ids.takeIn.value="SP1-2-W";
click("loadTake");
assert.equal(ids.counts.textContent,unchanged);
assert.equal(ids.map.textContent,beforeMap);
assert.equal(ids.takeOut.value,"SP1-2-NNEEEEW");
assert.match(ids.notice.textContent,/unchanged/);
series(".EEEE");assert.match(ids.notice.textContent,/Parcel delivered/);
ids.takeIn.value="SP1-1-NEE";let suppressed=false;
ids.takeIn.fire("keydown",{key:"Enter",preventDefault(){suppressed=true;}});
assert(suppressed);assert.equal(ids.room.value,"0");
series("EEEE");assert.match(ids.notice.textContent,/Parcel delivered/);
console.log("Ghost handoff: load cross-room, select, reject without changes, and win from an imported recording.");
