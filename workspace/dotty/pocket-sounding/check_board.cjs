"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
const {spawnSync}=require("node:child_process");
const html=fs.readFileSync(path.join(__dirname,"play.html"),"utf8");
assert.match(html,/<div id="announce"[^>]+role="status"[^>]+aria-live="polite"[^>]+aria-atomic="true"/);
const program=html.match(/<script>([\s\S]+?)<\/script>/)[1];
const ref=spawnSync(process.argv[2]||"python3",["-B","-c",String.raw`
import json
import cave
queue=[(cave.START,"")]
seen={cave.START}
for p,hops in queue:
    for key,direction in cave.SHORT.items():
        q=cave.advance(p,direction)
        if q in cave.PLACES and q not in seen:
            seen.add(q)
            queue.append((q,hops+key))
rows=[]
for pos,hops in queue:
    g=cave.Game()
    known={cave.START}
    for k in hops:
        g.act(k)
        known.add(g.pos)
    assert g.pos==pos and not g.done
    echo=g.act("ping").splitlines()
    def chart(points):
        labels={}
        for y,x in points:
            if not(1<=y<=6 and 1<=x<=7): continue
            sq=(y,x)
            v=cave.CAVE[y][x]
            kind="wall" if v=="#" else "exit" if v=="X" else "token" if sq in cave.TARGETS-g.found else "passage"
            labels[cave.coord(sq)]=kind
        return labels
    before=chart(known)
    for direction in cave.VECTORS:
        cells=cave.ray(pos,direction)
        known.update(cells)
        known.add(cave.advance(cells[-1] if cells else pos,direction))
    rows.append([hops,cave.coord(pos),len(g.found),echo,before,chart(known)])
print(json.dumps(rows))
`],{cwd:__dirname,encoding:"utf8"});
assert.equal(ref.status,0,ref.stderr);
const rows=JSON.parse(ref.stdout);
function el(){return{
 textContent:"", attrs:{}, events:{}, children:[],
 append(...c){this.children.push(...c)},
 prepend(c){this.children.unshift(c)},
 replaceChildren(...c){this.children=c},
 setAttribute(a,v){this.attrs[a]=v},
 addEventListener(e,fn){this.events[e]=fn}
};}
const ids=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],el()]));
const buttons=[...html.matchAll(/data-action="([^"]+)"/g)].map(m=>Object.assign(el(),{dataset:{action:m[1]}}));
const byAction=Object.fromEntries(buttons.map(b=>[b.dataset.action,b]));
let keydown;
vm.runInNewContext(program,{
 document:{getElementById:id=>ids[id],querySelectorAll:()=>buttons,createElement:el},
 addEventListener:(k,fn)=>{assert.equal(k,"keydown");keydown=fn}
});
const click=a=>byAction[a].events.click();
function key(k,extra={}){
 let handled=false;
 keydown({key:k,preventDefault(){handled=true},...extra});
 return handled;
}
function stats(p,h,n,t){
 assert.equal(ids.position.textContent,"Position: "+p);
 assert.equal(ids.hearts.textContent,"Hearts: "+h+" of 3");
 assert.equal(ids.pings.textContent,"Pings: "+n+" of 6");
 assert.equal(ids.tokens.textContent,"Tokens: "+t+" of 2");
 for(const key of ["position","hearts","pings","tokens"])
  assert.ok(ids.announce.textContent.includes(ids[key].textContent));
}
function latest(){
 const [h,ul]=ids.journal.children[0].children;
 return [h.textContent+":",...ul.children.map(c=>c.textContent)];
}
assert.equal(rows.length,30);
function checkChart(expected,here){
 assert.equal(ids["chart-summary"].textContent,
   "Survey chart ("+Object.keys(expected).length+" of 42 squares charted)");
 const symbols={unknown:"?",wall:"#",exit:"X",token:"T",passage:"·"};
 assert.equal(ids.chart.children.length,6);
 ids.chart.children.forEach((row,y)=>{
   assert.equal(row.children.length,8);
   assert.equal(row.children[0].textContent,String(y+1));
   row.children.slice(1).forEach((td,x)=>{
     const at="ABCDEFG"[x]+String(y+1);
     const kind=expected[at]||"unknown";
     const current=at===here;
     assert.equal(td.className,kind+(current?" here":""));
     assert.equal(td.children[0].textContent,current?"@":symbols[kind]);
     assert.equal(td.children[1].textContent,(current?"Your position, ":"")+(kind==="unknown"?"uncharted":kind));
   });
 });
}
for(const [route,pos,found,echo,before,after] of rows){
 click("reset");
 for(const k of route)click(k);
 stats(pos,3,6,found);
 checkChart(before,pos);
 click("p");
 stats(pos,3,5,found);
 assert.deepEqual(latest(),echo);
 checkChart(after,pos);
 assert.ok(ids.announce.textContent.includes(echo[1]));
 assert.equal(ids.origin.textContent,"Latest echo from "+pos+" (your current position).");
}
click("reset");
click("s");click("e");
stats("A2",2,6,0);
checkChart({A1:"passage",A2:"passage",B2:"wall"},"A2");
click("reset");
checkChart({A1:"passage"},"A1");
key("P"); const first=ids.journal.children[0];
for(let j=0;j<3;j++) assert.ok(key("ArrowDown"));
stats("A4",3,5,1);
assert.equal(ids.origin.textContent,"Latest echo from A1. You are now at A4.");
assert.equal(first,ids.journal.children[0]);
assert.match(first.children[1].children[2].textContent,/token at 3/);
assert.equal(ids.chart.children[3].children[1].children[1].textContent,"Your position, passage");
assert.equal(ids.chart.children[0].children[5].children[1].textContent,"uncharted");
for(const segment of ["ee","ss","eeee","nnnnn"]){
 click("p");
 for(const k of segment) click(k);
}
stats("G1",3,1,2);
assert.match(ids.result.textContent,/Out of the cave/);
assert.equal(ids.journal.children.length,5);
for(const a of "neswp")assert.equal(byAction[a].attrs["aria-disabled"],"true");
click("w");stats("G1",3,1,2);
click("reset");
assert.equal(ids.journal.children.length,0);
const help = {closest: selector => selector.includes("details") ? {} : null};
const play = {closest: () => null};
for(const k of ["ArrowUp","P","Enter"," "]) assert.equal(key(k,{target:help}),false,"Survey chart owns "+k);
stats("A1",3,6,0);
assert.equal(ids.journal.children.length,0);
assert.ok(key("P",{target:play}));
stats("A1",3,5,0);
assert.ok(key("ArrowDown",{target:play}));
stats("A2",3,5,0);
click("reset");
for(let n=0;n<7;n++)click("p");
stats("A1",3,0,0);
assert.equal(ids.journal.children.length,6);
assert.equal(byAction.p.attrs["aria-disabled"],"true");
assert.equal(byAction.s.attrs["aria-disabled"],"false");
assert.ok(key("ArrowUp",{repeat:true}));
assert.ok(!key("ArrowUp",{ctrlKey:true}));
stats("A1",3,0,0);
for(let n=0;n<3;n++)key("ArrowUp");
stats("A1",0,0,0);
assert.match(ids.announce.textContent,/No hearts left/);
click("s");stats("A1",0,0,0);
click("reset");
stats("A1",3,6,0);
console.log("All 120 text echo rays match the terminal rules. Verified announced counts, five-reading win, old journal entries, full and empty supplies, keyboard repeat, loss lock, and reset. Checked 60 chart snapshots against walked and pinged squares.");
