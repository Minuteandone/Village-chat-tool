import assert from "node:assert/strict";
import {advance, boards, keys, room, won} from "./engine.mjs";

export function survey(g) {
  const encode=s=>s.join(","), start=encode(g.start);
  const states=new Map([[start,g.start]]), graph=new Map(), queue=[start];
  for(const key of queue) {
    const s=states.get(key), edges=[];
    graph.set(key,edges);
    if(won(g,s))continue; // The packaged game locks on delivery.
    for(let a=0;a<keys.length;a++) {
      const t=advance(g,s,a), j=encode(t);
      edges.push(j);
      if(!states.has(j)){states.set(j,t);queue.push(j);}
    }
  }
  const goals=queue.filter(key=>won(g,states.get(key)));
  function reverse(commands) {
    const predecessors=new Map(queue.map(key=>[key,[]]));
    for(const [from,edges] of graph) {
      edges.slice(0,commands).forEach(to=>predecessors.get(to).push(from));
    }
    const q=goals.slice(), d=new Map(q.map(k=>[k,0]));
    for(const to of q)for(const from of predecessors.get(to)) {
      if(!d.has(from)){d.set(from,d.get(to)+1);q.push(from);}
    }
    return d;
  }
  function forward(source, commands) {
    const layer=[source], d=new Map([[source,0]]);
    for(const from of layer) {
      if(won(g,states.get(from)))return d.get(from);
      for(const to of graph.get(from).slice(0,commands)) {
        if(!d.has(to)){d.set(to,d.get(from)+1);layer.push(to);}
      }
    }
  }
  const full=reverse(keys.length), arrows=reverse(keys.length-1);
  for(const key of queue){
    assert.equal(full.get(key),forward(key,keys.length));
    assert.equal(arrows.get(key),forward(key,keys.length-1));
  }
  return {states:queue.length, won:goals.length, stranded:queue.length-full.size,
    needFutureWait:full.size-arrows.size, maxRemaining:Math.max(...full.values()),
    arrowsOnlyAddsTurns:[...arrows].filter(([key,n])=>n>full.get(key)).length,
    startNeedsWait:!arrows.has(start)};
}
for(const [name,b] of Object.entries(boards)){
  console.log(name,JSON.stringify(survey(room(b.A,b.B))));
}
