'use strict';
const assert=require('node:assert/strict');
const rooms={
  practice:{title:'West wing',map:['AB','CD','EF'],lit:'A',exit:'F',distance:5},
  closing:{title:'Closing round',map:['ABC','D#E','FGH','.IJ'],lit:'BFG',exit:'J',distance:13},
};

function make(spec){
  const cells=Array.from(spec.map.join('')).filter(c=>/[A-Z]/.test(c));
  const n=cells.length, full=(1<<n)-1;
  const code=(mask,at)=>mask*n+at, decode=key=>[Math.floor(key/n),key%n];
  const links=cells.map(c=>{
    const y=spec.map.findIndex(s=>s.includes(c)),x=spec.map[y].indexOf(c);
    return [[0,-1],[-1,0],[1,0],[0,1]].flatMap(([dx,dy])=>{
      const j=cells.indexOf(spec.map[y+dy]?.[x+dx]);
      return j<0?[]:[j];
    });
  });
  const start=code([...spec.lit].reduce((sum,c)=>sum|(1<<cells.indexOf(c)),0),0);
  const goal=code(full,cells.indexOf(spec.exit));
  function move(key,to){
    const [mask,at]=decode(key);
    return links[at].includes(to)?code(mask^(1<<to),to):null;
  }
  function next(key){return links[key%n].map(j=>move(key,j))}
  function prev(key){
    const [mask,at]=decode(key);
    return links[at].map(j=>code(mask^(1<<at),j));
  }
  function summary(key){
    const [mask,at]=decode(key);
    return {room:cells[at],lit:cells.filter((_,i)=>mask&(1<<i)).join(''),won:key===goal};
  }
  return {spec,cells,links,total:(full+1)*n,n,start,goal,move,next,prev,summary};
}

function flood(total,start,edges){
  const d=new Int32Array(total).fill(-1), ways=Array(total).fill(0n), queue=[start];
  d[start]=0;ways[start]=1n;
  for(const state of queue)for(const next of edges(state)){
    if(d[next]===-1){d[next]=d[state]+1;ways[next]=ways[state];queue.push(next);}
    else if(d[next]===d[state]+1)ways[next]+=ways[state];
  }
  return {d,ways,queue};
}

function validate(name){
  const room=make(rooms[name]);
  const back=flood(room.total,room.goal,room.prev);
  const forward=flood(room.total,room.start,room.next);
  assert.equal(back.d[room.start],room.spec.distance);
  assert.equal(forward.d[room.goal],room.spec.distance);
  assert.equal(back.ways[room.start],1n);
  assert.equal(forward.ways[room.goal],1n);
  let arcs=0,checks=0;
  for(let state=0;state<room.total;state++){
    const a=room.next(state), b=room.prev(state);
    for(const to of a){
      assert(room.prev(to).includes(state));
      assert.equal(back.d[to]<0,back.d[state]<0);
      // Reverse the state change by walking back, forth, and back.
      const one=room.move(to,state%room.n);
      const two=room.move(one,to%room.n);
      assert.equal(room.move(two,state%room.n),state);
      arcs++;
    }
    for(const from of b)assert(room.next(from).includes(state));
    if(back.d[state]>0){
      const decreasing=a.filter(x=>back.d[x]===back.d[state]-1);
      assert(decreasing.length);
      assert.equal(back.ways[state],decreasing.reduce((sum,x)=>sum+back.ways[x],0n));
      checks++;
    }
  }
  let key=room.start,route='';
  while(key!==room.goal){
    const choices=room.next(key).filter(x=>back.d[x]===back.d[key]-1);
    assert.equal(choices.length,1);
    key=choices[0];route+=room.summary(key).room;
  }
  assert.equal(route.length,room.spec.distance);
  return {name,total_states:room.total,verified_arcs:arcs,solvable_states:back.queue.length,
    checked_shortest_counts:checks,shortest_moves:route.length,shortest_routes:'1',route};
}
module.exports={rooms,make,flood,validate};
if(require.main===module){
  const [name='practice',route]=process.argv.slice(2);
  if(name==='--verify'){
    // Default audit output has no solutions.
    const data=Object.keys(rooms).map(k=>{const {route,...row}=validate(k);return row});
    console.log(JSON.stringify(data,null,2));
  }else if(!Object.hasOwn(rooms,name)){
    console.error('Usage: node keeper.cjs [practice|closing] [room letters|--solve] | --verify');
    process.exitCode=2;
  }else{
    const room=make(rooms[name]);
    if(route==='--solve')console.log(validate(name).route);
    else{
      let key=room.start;
      console.log(room.spec.title+'\n'+room.spec.map.join('\n'));
      console.log('Start',room.summary(key),'Exit: '+room.spec.exit);
      for(const letter of (route||'').toUpperCase()){
        const next=room.move(key,room.cells.indexOf(letter));
        if(next===null){console.error('No door from '+room.summary(key).room+' to '+letter);process.exitCode=2;break;}
        key=next;console.log(room.summary(key));
        if(key===room.goal){console.log('All lit. Closing round complete.');break;}
      }
    }
  }
}
