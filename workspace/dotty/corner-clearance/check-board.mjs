import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";

const getFile=name=>fs.readFileSync(new URL(name,import.meta.url),"utf8");
const src=getFile("pallet.mjs").split('if(process.argv[2]==="--verify")')[0];
const engine=vm.runInNewContext(src+";({MAP,START,GOAL,V,ACT,next,shortest})");
const html=getFile("play.html");
const ids=[...html.matchAll(/ id="([^"]+)"/g)].map(m=>m[1]);
assert.equal(new Set(ids).size,ids.length);
const elem=()=>({className:"",textContent:"",children:[],attr:{},appendChild(e){this.children.push(e);},setAttribute(k,v){this.attr[k]=v;}});
const el=Object.fromEntries(ids.map(name=>[name,elem()]));
const context=vm.createContext({document:{createElement:elem,getElementById:id=>el[id]}});
vm.runInContext(html.match(/<script>([\s\S]+)<\/script>/)[1],context);
const format=([x,y,d])=>[[x,y],[x+engine.V[d][0],y+engine.V[d][1]]];
const json=JSON.stringify;
const methods=engine.shortest(engine.MAP,engine.START,engine.GOAL);
assert.equal(methods.reachable,90);
let previewCount=0, highlighted=0;
for(const str of methods.records.keys()){
  const st=str.split(",").map(Number), cells=format(st);
  vm.runInContext("position="+json(cells)+";picked=null;history=[];render();",context);
  for(const [i,action] of engine.ACT.entries()){
    const got=vm.runInContext("proposal(position,"+json(action)+")",context);
    const expected=engine.next(engine.MAP,st,i);
    assert.equal(got.blocked.length===0,expected!==null);
    if(expected)assert.equal(json(got.dest),json(format(expected)));
    if(i>=4){
      const pivot=i<6?0:1;
      assert.equal(json(got.corner),json([0,1].map(j=>cells[1-pivot][j]+got.dest[1-pivot][j]-cells[pivot][j])));
    }else assert.equal(got.corner,null);
    if(str!==engine.GOAL.join()){
      el[action].onclick();
      assert.equal(el.apply.disabled,expected===null);
      assert.equal(el[action].attr["aria-pressed"],"true");
      if(got.corner?.every(n=>n>=0&&n<7)){
        const tile=el.board.children[got.corner[1]*7+got.corner[0]];
        assert.match(tile.className,/\bsweep\b/);
        assert.equal(tile.className.includes("blocked"),engine.MAP[got.corner[1]][got.corner[0]]==="#");
        highlighted++;
      }
    }
    previewCount++;
  }
}
el.reset.onclick();assert.equal(el.board.children.length,49);
el.N.onclick();el.apply.onclick();assert.match(el.position.textContent,/0 moves/);
for(const a of methods.goal.path){el[a].onclick();assert.equal(el.apply.disabled,false);el.apply.onclick();}
assert.match(el.preview.textContent,/Docked in 18 moves/);
assert(engine.ACT.every(a=>el[a].disabled));
el.undo.onclick();assert.match(el.position.textContent,/17 moves/);
el.reset.onclick();assert.match(el.position.textContent,/A A1 · B B1 · 0 moves/);
console.log(previewCount+" previews matched terminal movement; "+highlighted+" in-board sweep marks, blocked apply, win lock, undo and reset passed.");
