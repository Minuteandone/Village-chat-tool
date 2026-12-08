import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
const read=name=>readFileSync(new URL(name,import.meta.url),"utf8");
const html=read("room.html");
const script=html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
assert.ok(script);
assert.doesNotMatch(html,/(?:\bsrc|\bhref)\s*=|@import|\burl\(/i);
class Element {
  constructor(tag){this.tag=tag;this.children=[];this.attrs={};this.events={};this.style={setProperty(){}};this.dataset={};}
  append(el){this.children.push(el);}
  replaceChildren(){this.children=[];}
  setAttribute(key,value){this.attrs[key]=value;}
  addEventListener(key,fn){this.events[key]=fn;}
  trigger(key="click"){if(!this.disabled)this.events[key]();}
}
const names=["scene","status","cameras","layers","verdict","change","reset"];
const nodes=Object.fromEntries(names.map(x=>[x,new Element("div")]));
nodes.scene.value="threeFittingPairs";
runInNewContext(script,{document:{getElementById:id=>nodes[id],createElement:name=>new Element(name)}});
const panels=()=>nodes.cameras.children;
const covers=()=>panels().map(c=>c.children[1]);
const pixels=()=>panels().flatMap(c=>c.children[3].children);
const press=n=>pixels()[n].trigger();
const won=()=>nodes.change.textContent.startsWith("Exhibit repaired.");
assert.equal(pixels().length,48);
assert.equal(nodes.verdict.textContent,"All three cameras do not fit: 2 unsupported pixels.");
for(const [i,cover] of covers().entries()){
  cover.trigger();
  assert.equal(nodes.verdict.textContent,"The two open cameras fit.");
  assert.equal(cover.attrs["aria-pressed"],"true");
  assert.equal(pixels().filter(x=>x.disabled).length,16);
  press(i*16); // Covered buttons cannot edit a pixel.
  assert.equal(pixels().filter(x=>x.attrs["aria-pressed"]==="true").length,0);
  cover.trigger();
  assert.match(nodes.verdict.textContent,/2 unsupported pixels/);
}
const fixture=JSON.parse(read("cases.json")).threeFittingPairs;
const planes=Object.keys(fixture);
function cubeWitness(display,ignored){
  const cols=[[0,1],[0,2],[1,2]];
  const lit=new Set(), all=new Set();
  const cubes=Array.from({length:64},(_,i)=>[i%4,(i>>2)%4,i>>4]);
  for(const [j,name] of planes.entries())if(j!==ignored){
    display[name].flatMap((line,r)=>Array.from(line,(c,k)=>[c,r,k])).forEach(([c,r,k])=>{
      if(c==="#")all.add([j,r,k].join("/"));
    });
  }
  const max=cubes.filter(c=>{
    const keys=cols.map(([a,b],j)=>[j,c[b],c[a]].join("/")).filter((_,i)=>i!==ignored);
    if(!keys.every(key=>all.has(key)))return false;
    keys.forEach(x=>lit.add(x));
    return true;
  });
  return {max,missing:[...all].filter(k=>!lit.has(k)),lit};
}
let repairs=0;
for(let j=-1;j<3;j++){
  for(let k=0;k<48;k++){
    nodes.reset.trigger();
    const [p,row,col]=[k>>4,(k>>2)%4,k%4];
    if(p===j)continue;
    const v=structuredClone(fixture), line=v[planes[p]][row];
    v[planes[p]][row]=line.slice(0,col)+(line[col]==="#"?".":"#")+line.slice(col+1);
    press(k);
    if(j!==-1)covers()[j].trigger(); // Demonstrate that covering leaves the edit intact.
    const w=cubeWitness(v,j);
    assert.equal(nodes.status.dataset.state,w.missing.length?"miss":"fits");
    assert.equal(won(),j===-1&&k===43);
    repairs+=Number(won());
    assert.equal(pixels().filter(x=>x.dataset.kind==="missing").length,w.missing.length);
    assert.equal(pixels().filter(x=>x.attrs["aria-pressed"]==="true").length,1);
    const actualLayers=nodes.layers.children.map(x=>x.children[1].textContent);
    const fromLayers=actualLayers.flatMap((layer,z)=>layer.split("\n")
      .flatMap((row,y)=>row.split(" ").flatMap((pixel,x)=>pixel==="■"?[[x,y,z]]:[])));
    assert.deepEqual(fromLayers,w.max);
  }
}
assert.equal(repairs,1);
nodes.reset.trigger();
press(0);
press(4);
assert.equal(pixels()[0].attrs["aria-pressed"],"false");
assert.equal(pixels()[4].attrs["aria-pressed"],"true");
press(4);
assert.equal(pixels().filter(x=>x.attrs["aria-pressed"]==="true").length,0);
nodes.scene.value="closedLoop";
nodes.scene.trigger("change");
assert.equal(pixels().length,12);
assert.match(nodes.verdict.textContent,/6 unsupported pixels/);
covers()[0].trigger();
assert.match(nodes.verdict.textContent,/two open cameras fit/);
nodes.scene.value="threeFittingPairs";
nodes.scene.trigger("change");
assert.equal(pixels().length,48);
assert.equal(pixels().filter(x=>x.disabled).length,0);
assert.match(nodes.verdict.textContent,/2 unsupported pixels/);
console.log("144 edit/cover combinations: one repair, every layered cube and missing count matched. Reset, no-op, and exhibit switching passed.");
