"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const {spawnSync} = require("node:child_process");
const vm = require("node:vm");
const path = require("node:path");
const html = fs.readFileSync(path.join(__dirname,"play.html"),"utf8");
const script = html.match(/<script>([\s\S]+?)<\/script>/)[1];
for (const [d,label] of ["↑ North", "→ East", "↓ South", "← West"].entries()) {
  assert(html.includes('id="signal-'+d+'">'+label+'</button>'), "Missing initial signal label");
}

const oracle = spawnSync(process.argv[2] || "python3",["-B","-c",String.raw`
import json, post
paths = {post.START:""}
queue = [post.START]
for p in queue:
    for d in "NESW":
        q = post.step(p,d)
        if q not in paths:
            paths[q] = paths[p] + d
            queue.append(q)
print(json.dumps({
    "dock": post.DOCKS,
    "walls": [[(y,x) for y,row in enumerate(board) for x,c in enumerate(row) if c=="#"] for board in post.MAPS],
    "rows": [[paths[p],p,[post.step(p,d) for d in "NESW"]] for p in queue]
}))
`],{cwd:__dirname,encoding:"utf8"});
assert.equal(oracle.status,0,oracle.stderr);
const {rows,dock,walls} = JSON.parse(oracle.stdout);
function stub() {
  return {
    textContent:"", className:"", kids:[], attrs:{}, events:{},
    replaceChildren(...kids){this.kids=kids},
    setAttribute(k,v){this.attrs[k]=v},
    addEventListener(k,fn){this.events[k]=fn}
  };
}
const els = Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],stub()]));
let keydown;
vm.runInNewContext(script,{
  document:{getElementById:id=>els[id],createElement:stub},
  addEventListener:(name,fn)=>{assert.equal(name,"keydown");keydown=fn}
});
const signal = d=>els["signal-"+d];
const click = id=>els[id].events.click();
const key = (k,extra={})=>{
  let handled=false;
  keydown({key:k,preventDefault(){handled=true},...extra});
  return handled;
};
const label=([y,x])=>"ABCD"[x]+(y+1);
const finished=p=>JSON.stringify(p)===JSON.stringify(dock);
function check(p,n) {
  const won=finished(p);
  for (let i=0;i<2;i++) {
    const grid=els["grid-"+i];
    const cells=grid.kids;
    assert.equal(cells.length,16);
    assert.deepEqual(cells.flatMap((c,j)=>c.className.includes("wall")?[j]:[]),walls[i].map(([y,x])=>y*4+x));
    assert.ok(grid.attrs["aria-label"].includes(walls[i].map(label).join(", ")));
    const [y,x]=p[i], [dy,dx]=dock[i];
    assert.equal(cells.filter(c=>c.className.includes("courier")).length,1);
    assert.match(cells[y*4+x].className,/courier/);
    assert.match(cells[dy*4+dx].className,/dock/);
    assert.equal(els["coord-"+i].textContent,"Courier "+label(p[i])+" · dock "+label(dock[i]));
  }
  assert.equal(els.count.textContent,(won?"Delivered in ":"")+n+(n===1?" signal":" signals")+(won?"!":""));
  assert.equal(els.undo.attrs["aria-disabled"],String(n===0));
  for(let d=0;d<4;d++) assert.equal(signal(d).attrs["aria-disabled"],String(won));
}
let checked=0;
for(const [route,p,after] of rows) {
  click("reset");
  for(const move of route) click("signal-"+"NESW".indexOf(move));
  check(p,route.length);
  for(let d=0;d<4;d++){
    for(let i=0;i<2;i++){
      const directions=["North","East","South","West"];
      const name=i===0?"Street":"Arcade";
      const blocked=label(p[i])===label(after[d][i]);
      assert.equal(signal(d).kids[i+1].attrs["aria-label"],name+" "+directions[(d+i)%4]+(blocked?" blocked":" clear"));
    }
    if(finished(p)) continue;
    click("signal-"+d);
    check(after[d], route.length+1);
    click("undo");
    check(p,route.length);
    checked++;
  }
}
assert.equal(rows.length,118);
assert.equal(checked,468);
click("reset");
const start=rows[0][1];
const help = {closest: selector => selector.includes("details") ? {} : null};
const play = {closest: () => null};
for(const k of ["ArrowUp","z","Enter"," "]) assert.equal(key(k,{target:help}),false,"Legend owns "+k);
check(start,0);
assert.ok(key("ArrowRight",{target:play}));
check(rows[0][2][1],1);
click("reset");
assert.ok(key("ArrowLeft",{repeat:true}));
assert.ok(!key("ArrowLeft",{shiftKey:true}));
check(start,0);
assert.ok(key("ArrowLeft")); // blocked on both maps, but counts and can be undone
check(start,1);
assert.match(els.report.textContent,/Street held\. Arcade held\./);
assert.ok(key("z"));
check(start,0);
for(const c of "eeeswswwsw") assert.ok(key(c));
check(dock,10);
assert.ok(key("ArrowDown"));
check(dock,10);
assert.ok(key("z"));
assert.equal(els.count.textContent,"9 signals");
assert.ok(key("w"));
check(dock,10);
click("reset");
check(start,0);
console.log("All 118 reachable layouts, 472 signal previews, 468 playable moves and undos, keyboard win, win lock, repeat, and reset matched the Python rules.");
