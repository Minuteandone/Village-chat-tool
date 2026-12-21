'use strict';
const assert = require('node:assert/strict');
const ROOMS = {practice:{start:'.A.....',goal:'.....A.'},main:{start:'ABC...D',goal:'...ACDB'}};
function move(s,action){
  if(action==='T') return [2,0,1,4,5,6,3].map(i=>s[i]).join('');
  if(action==='X') return s[3]+s.slice(1,3)+s[0]+s.slice(4);
  throw Error('Use T (turn) or X (exchange).');
}
const moves=s=>['T','X'].map(a=>[a,move(s,a)]).filter(([,n])=>n!==s);
function explore(start, outgoing=moves) {
  const queue=[start], seen=new Map([[start,{distance:0,ways:1,route:''}]]);
  for(const s of queue){
    const prior=seen.get(s),d=prior.distance+1;
    for(const [a,n] of outgoing(s)){
      if(!seen.has(n)){seen.set(n,{distance:d,ways:prior.ways,route:prior.route+a});queue.push(n);}
      else if(seen.get(n).distance===d)seen.get(n).ways+=prior.ways;
    }
  }
  return seen;
}
// Compare with moving each uniquely named case between stations, rather than
// replacing an entire row, and build reverse edges by inversion of the result.
function independent(s,a){
  const into=new Array(7).fill('.');
  for(let i=0;i<7;i++)if(s[i]!=='.'){
    const j = a==='X' ? (i===0?3:i===3?0:i) : (i<3?(i+1)%3:3+(i-3+3)%4);
    into[j]=s[i];
  }
  return into.join('');
}
function verify(){
  const summary={};
  for(const [name,{start,goal}] of Object.entries(ROOMS)){
    const states=explore(start),reverse=new Map(Array.from(states.keys(),s=>[s,[]]));let checks=0;
    for(const s of states.keys())for(const a of ['T','X']){
      const n=independent(s,a);assert.equal(n,move(s,a));checks++;
      if(n!==s)reverse.get(n).push([a,s]);
    }
    const back=explore(goal,s=>reverse.get(s));
    for(const s of states.keys()){
      const forward=explore(s).get(goal), backwards=back.get(s);
      assert.equal(forward.distance,backwards.distance);assert.equal(forward.ways,backwards.ways);
    }
    const win=states.get(goal);assert.equal(win.ways,1);assert.equal(win.distance,name==='main'?15:5);
    const path=replay(start,goal,win.route);
    assert.equal(path.at(-1),goal);
    let fullSwaps=0;for(let i=0;i<win.route.length;i++)
      if(win.route[i]==='X'&&path[i][0]!=='.'&&path[i][3]!=='.')fullSwaps++;
    assert.equal(fullSwaps, name==='main'?1:0);
    summary[name]={states:states.size,checked_moves:checks,minimum:win.distance,shortest_paths:win.ways,
      can_finish_from_every_position:back.size===states.size,loaded_gate_swaps_in_shortest:fullSwaps};
    if(name==='main'){
      const dropOnly=s=>moves(s).filter(([a])=>a!=='X'||s[0]==='.'||s[3]==='.');
      const alternate=explore(start,dropOnly).get(goal);
      assert.equal(alternate.distance,16);
      summary[name].minimum_without_loaded_swap=alternate.distance;
    }
    assert.equal(states.size,name==='main'?840:7);
  }
  return summary;
}
function replay(start,goal,route){
  const path=[start];
  for(const [i,a] of [...route].entries()) {
    const prev=path.at(-1);
    if(prev===goal)throw Error('Already finished before action '+(i+1));
    const s=move(prev,a);
    if(s===prev)throw Error('Nothing to move at action '+(i+1));
    path.push(s);
  }
  return path;
}
function cli(args,print=console.log){
  if(args[0]==='--verify'){print(JSON.stringify(verify(),null,2));return;}
  const name=args[0]||'practice', room=ROOMS[name];
  if(!Object.hasOwn(ROOMS,name))throw Error('Choose practice or main.');
  const path=replay(room.start,room.goal,(args[1]||'').toUpperCase().replace(/\s/g,''));
  const draw=s=>s.slice(0,3).split('').join(' ')+' | '+s.slice(3).split('').join(' ');
  print('Inner | Outer  (exchange at first slot on each tray)');
  print('Target: '+draw(room.goal));
  path.forEach((s,i)=>print(String(i).padStart(2,' ')+'  '+draw(s)));
  print(path.at(-1)===room.goal?'Delivered.':'T = turn both trays; X = exchange at the gate.');
}
module.exports={ROOMS,move,moves,explore,verify,replay,cli};
if(require.main===module){try{cli(process.argv.slice(2))}catch(error){console.error(error.message);process.exitCode=1}}
