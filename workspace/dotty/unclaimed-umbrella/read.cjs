'use strict';
const assert=require('node:assert/strict');
const story=require('./story.json');
const start=story.intro[0], end=story.end[0];
const lanes=Object.values(story.lanes).map(x=>x.cards);

function weave(prefix=[],a=0,b=0){
 if(a===lanes[0].length&&b===lanes[1].length)return [[start,...prefix,end]];
 return [
   ...(a<lanes[0].length?weave([...prefix,lanes[0][a]],a+1,b):[]),
   ...(b<lanes[1].length?weave([...prefix,lanes[1][b]],a,b+1):[])
 ];
}
function legal(route){
 if(route[0]!==start||route.at(-1)!==end||route.length!==Object.keys(story.cards).length)return false;
 if(new Set(route).size!==route.length||route.some(id=>!Object.hasOwn(story.cards,id)))return false;
 return lanes.every(lane=>lane.every((id,i)=>i===0||route.indexOf(lane[i-1])<route.indexOf(id)));
}
function* permutations(xs,prefix=[]){
 if(!xs.length){yield prefix;return}
 for(let i=0;i<xs.length;i++)yield*permutations(xs.slice(0,i).concat(xs.slice(i+1)),prefix.concat(xs[i]));
}
function verify(){
 const all=weave(), keys=new Set(all.map(a=>a.join(' ')));
 assert.equal(keys.size,all.length);
 const middle=lanes.flat();
 assert.equal(Object.keys(story.cards).length,middle.length+2);
 for(const card of Object.values(story.cards)){
  assert(card.title.trim()&&Array.isArray(card.body)&&card.body.length>=2);
  assert(card.body.every(p=>typeof p==='string'&&p.trim()));
 }
 let checked=0, valid=0;
 for(const seq of permutations(middle)){
  const route=[start,...seq,end];
  assert.equal(legal(route),keys.has(route.join(' ')));
  checked++;if(legal(route))valid++;
 }
 assert.equal(valid,20);
 assert.equal(legal([end,...middle,start]),false);
 assert.equal(legal([start,...middle.slice(1),middle[1],end]),false);
 const tracks=Object.fromEntries(all.reduce((m,r)=>m.set(r[1],(m.get(r[1])||0)+1),new Map()));
 return {cards:Object.keys(story.cards).length,middle_orders_checked:checked,valid_reading_orders:valid,first_middle_card_counts:tracks};
}
if(require.main===module){
 const arg=process.argv[2]||'len';
 if(arg==='--verify')console.log(JSON.stringify(verify(),null,2));
 else {
  const r=arg==='len'?[start,...lanes[0],...lanes[1],end]:arg==='noor'?[start,...lanes[1],...lanes[0],end]:[start,...arg.split(','),end];
  if(!legal(r)){console.error('Use len, noor, --verify, or a legal comma-separated order of the six middle cards.');process.exitCode=2;}
  else {
   console.log('# '+story.title);
   for(const id of r){console.log('\n## '+story.cards[id].title+'\n\n'+story.cards[id].body.join('\n\n'))}
  }
 }
}
module.exports={story,weave,legal,verify};
