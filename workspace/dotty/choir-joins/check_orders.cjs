'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(require('node:path').join(__dirname,'orders.html'),'utf8');
assert.doesNotMatch(html,/<(?:script|link)[^>]+(?:src|href)=/i);
const js=html.match(/<script>([\s\S]+)<\/script>/)[1];

class El {
 constructor(tag){this.tag=tag;this.children=[];this.events={};this.attrs={};this.dataset={};this.value='';}
 append(el){this.children.push(el);}
 replaceChildren(){this.children=[];}
 addEventListener(k,f){this.events[k]=f;}
 setAttribute(k,v){this.attrs[k]=String(v);}
 fire(k){if(k!=='click'||!this.disabled)this.events[k]();}
}
const els=Object.fromEntries('pattern tree swap timeline status back next reset'.split(' ').map(k=>[k,new El(k)]));
const {pattern,tree,swap,timeline,status,back,next,reset}=els;
const document={getElementById:k=>els[k],createElement:k=>new El(k),createElementNS:(_,k)=>new El(k)};
vm.runInNewContext(js,{document});
assert.equal(pattern.children.length,15);
const counts=new Set(), orders=new Set();
let handoffs=0,views=0;
const points=()=>tree.children.filter(e=>e.tag==='path').map(e=>e.attrs.d).join('|');
const nodes=()=>tree.children.filter(e=>e.tag==='rect').map(e=>e.attrs);
const mask=s=>s.split('+').reduce((a,b)=>a|({E:1,T:2,B:4,C:8}[b]),0);
for(let i=0;i<15;i++){
 pattern.value=String(i);pattern.fire('change');
 const balanced=!swap.disabled, geometry=points();
 counts.add(nodes().filter(e=>![1,2,4,8,15].includes(+e['data-mask'])).map(e=>e['data-mask']).sort().join('/'));
 for(let k=0;k<(balanced?2:1);k++){
  const chronological=timeline.children.map(e=>mask(e.textContent.split(' → ')[1]));
  orders.add(chronological.join('/'));
  assert.equal(chronological.at(-1),15);
  for(let s=0;s<=3;s++){
   assert.equal(points(),geometry);
   assert.match(status.textContent,new RegExp('Join '+s+' of 3'));
   const expected=new Set([1,2,4,8,...chronological.slice(0,s)]);
   assert.deepEqual(nodes().filter(e=>e['data-built']==='true').map(e=>+e['data-mask']).sort((a,b)=>a-b),[...expected].sort((a,b)=>a-b));
   assert.equal(timeline.children.filter(e=>e.dataset.done==='true').length,s);
   assert.equal(next.disabled,s===3);
   views++;
   next.fire('click');
  }
  back.fire('click');assert.match(status.textContent,/Join 2 of 3/);
  reset.fire('click');assert.match(status.textContent,/Join 0 of 3/);
  if(balanced&&k===0){
   next.fire('click');swap.fire('click');
   assert.match(status.textContent,/Join 1 of 3/);
   assert.equal(points(),geometry);
   assert.equal(timeline.children[0].dataset.done,'true');
   assert.equal(mask(timeline.children[0].textContent.split(' → ')[1]),chronological[1]);
   reset.fire('click');
   handoffs++;
  }
 }
}
assert.equal(views,72);assert.equal(handoffs,3);assert.equal(counts.size,15);assert.equal(orders.size,18);
console.log('15 unchanged tree layouts, all 18 orders and 72 views checked; swapping a pair mid-build keeps the step count.');
