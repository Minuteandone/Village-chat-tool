'use strict';
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const html=fs.readFileSync(require('node:path').join(__dirname,'board.html'),'utf8');
assert.doesNotMatch(html,/<(?:script|link)[^>]+(?:src|href)=/i);
const src=html.match(/<script>([\s\S]+)<\/script>/)[1];

class Element {
  constructor(){this.children=[];this.dataset={};this.events={};this.attr={};}
  append(el){this.children.push(el);}
  replaceChildren(...el){this.children=el;}
  setAttribute(k,v){this.attr[k]=v;}
  addEventListener(event,f){this.events[event]=f;}
  click(){if(!this.disabled)this.events.click();}
  focus(){this.focused=true;}
}
const ids=Object.fromEntries(['board','status','undo','reset'].map(id=>[id,new Element()]));
const document=new Element();
document.getElementById=id=>ids[id];
document.createElement=document.createElementNS=()=>new Element();
document.body=new Element();
vm.runInNewContext(src,{document});
const {board,status,undo,reset}=ids, nodes=board.children;
const tiles=Array.from({length:25},(_,i)=>nodes[i+Math.floor(i/5)]);
const rsum=[5,11,17,23,29].map(i=>nodes[i]),csum=nodes.slice(30,35),ink=nodes[35];
const press=(key,target=document.body)=>document.events.keydown({key,target,preventDefault(){}});
const find=i=>tiles.findIndex(t=>t.className.endsWith('current'));
assert.equal(find(),0);
assert.equal(undo.disabled,true);
tiles[6].click(); assert.match(status.textContent,/shares an edge/);
press('ArrowLeft'); assert.equal(find(),0);
press('ArrowRight',tiles[0]); assert.equal(find(),1); assert.equal(tiles[1].focused,true);
tiles[0].click(); assert.match(status.textContent,/already/);
undo.click(); assert.equal(find(),0);
for(const i of [1,2,7,12,17,22])tiles[i].click();
assert.match(status.textContent,/Save F/);assert.equal(find(),17);
reset.click();

// Enumerate from the finish via explicit coordinate neighbors, then reverse.
const full=[], stack=[[22]];
while(stack.length){
  const p=stack.pop(), i=p.at(-1);
  if(i===0){if(p.length===25)full.push(p.reverse());continue;}
  for(let j=0;j<25;j++)if(!p.includes(j)&&Math.abs(j%5-i%5)+Math.abs((j/5|0)-(i/5|0))===1)stack.push([...p,j]);
}
assert.equal(full.length,58);
let wins=0,prefixes=0;
for(const route of full){
  const rows=[0,0,0,0,0], cols=[0,0,0,0,0], turns=[];
  for(let k=1;k<25;k++){
    tiles[route[k]].click();
    assert.equal(find(),route[k]);
    const i=route[k-1];
    if(k>=2&&(route[k-2]%5===i%5)!==(route[k]%5===i%5)){
      rows[i/5|0]++; cols[i%5]++;turns.push(i);
    }
    assert.deepEqual(rsum.map(x=>+x.textContent.split('/')[0]),rows);
    assert.deepEqual(csum.map(x=>+x.textContent.split('/')[0]),cols);
    assert.deepEqual(ink.children.slice(1).map(x=>(x.attr.cy-.5)*5+x.attr.cx-.5),turns);
    prefixes++;
  }
  if(status.textContent.startsWith('Delivered!'))wins++;
  undo.click();assert.equal(find(),route[23]);
  reset.click();assert.equal(find(),0);
}
assert.equal(wins,1);
console.log(prefixes+' route prefixes checked, keyboard/invalid moves/undo/reset passed, exactly one win.');
