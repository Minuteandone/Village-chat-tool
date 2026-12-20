import { directions, levels, move, room, solve } from "./engine.mjs";

const key = s=>s.join(":");
export function recovery(g){
  const start=key(g.start), states=new Map([[start,g.start]]), predecessors=new Map(), edges=new Map();
  const witnesses=new Map([[start,""]]), queue=[start];
  for(const from of queue){
    const s=states.get(from), next=[];
    for(let k=0;k<4;k++){
      const t=move(g,s,k);
      if(!t)continue;
      const to=key(t);
      next.push([k,to]);
      if(!predecessors.has(to))predecessors.set(to,[]);
      predecessors.get(to).push(from);
      if(!states.has(to)){
        states.set(to,t);queue.push(to);
        witnesses.set(to,witnesses.get(from)+directions[k]);
      }
    }
    edges.set(from,next);
  }
  const won=queue.filter(from=>states.get(from)[0]===g.exit);
  const remaining=new Map(won.map(k=>[k,0])), wave=won.slice();
  for(const to of wave){
    for(const from of predecessors.get(to)||[]){
      if(!remaining.has(from)){remaining.set(from,remaining.get(to)+1);wave.push(from);}
    }
  }
  return {states,edges,witnesses,remaining};
}

export function hint(remaining,history){
  let n=0;
  while(n<history.length&&!remaining.has(key(history[history.length-1-n])))n++;
  if(n===history.length)throw Error("History lacks a recoverable position");
  return {undo:n,stepsAfterUndo:remaining.get(key(history[history.length-1-n]))};
}

export function replay(g,path){
  const history=[g.start];
  for(const c of path){
    const k=directions.indexOf(c);
    if(k<0)throw Error("Invalid direction");
    const to=move(g,history.at(-1),k);
    if(!to)throw Error("This path contains a blocked step");
    history.push(to);
  }
  return history;
}

export function audit(name){
  const {tiles,start,exit}=levels[name], g=room(tiles,start,exit), a=recovery(g);
  const traps=[];
  for(const [id,s] of a.states){
    const suffix=solve({...g,start:s});
    if(suffix?.d!==a.remaining.get(id))throw Error("Forward/reverse disagreement");
    const path=a.witnesses.get(id), h=replay(g,path), undo=hint(a.remaining,h).undo;
    if(key(h.at(-1))!==id||Boolean(undo)===Boolean(suffix))throw Error("History disagreement");
    if(!suffix)traps.push({path,undo,choices:a.edges.get(id).length});
  }
  return {total:a.states.size,traps,maxRemaining:Math.max(...a.remaining.values())};
}
