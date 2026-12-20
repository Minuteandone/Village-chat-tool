'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {story,weave}=require('./read.cjs');
const html=fs.readFileSync(__dirname+'/read.html','utf8');
const data=html.match(/id="story">([\s\S]*?)<\/script>/)[1];
assert.deepEqual(JSON.parse(data),story);
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
let scenes=0;
for(const order of weave()){
 const make=()=>({replaceChildren(...children){this.children=children},focus(){this.focused=true}});
 const nodes=new Map();
 const dom={createElement:make,getElementById(id){if(!nodes.has(id))nodes.set(id,make());return nodes.get(id);}};
 const get=dom.getElementById; get('story').textContent=data;
 vm.runInNewContext(script,{document:dom});
 const check=(id,i)=>{
   assert.equal(get('scene').textContent,story.cards[id].title);
   assert.deepEqual(get('prose').children.map(p=>p.textContent),story.cards[id].body);
   assert.equal(get('route').children.length,i+1);
   assert.equal(get('next').hidden,i!==6);
   scenes++;
 };
 check(order[0],0);
 for(let i=1;i<8;i++){
  const id=order[i],lane=Object.keys(story.lanes).find(k=>story.lanes[k].cards.includes(id));
  const b=get(lane||'next');
  assert(!b.hidden&&!b.disabled);b.onclick();check(id,i);
  assert(get('scene').focused);
 }
 get('back').onclick();check(order[6],6);
 get('restart').onclick();check(order[0],0);
}
console.log('20 routes; '+scenes+' scene, text, progress and ending checks.');
