// Narrow Counter: standard Node, no dependencies.
'use strict';
const assert = require('node:assert/strict');
const rewrites = [
  [/^[A-Z]\.$/, s => s[1]+s[0], 'slide'],
  [/^\.[A-Z]$/, s => s[1]+s[0], 'slide'],
  [/^[A-Z]{2}\.{2}$/, s => '..'+s[1]+s[0], 'lift'],
  [/^\.{2}[A-Z]{2}$/, s => s[3]+s[2]+'..', 'lift'],
];

function moves(row) {
  const result = [];
  for (let at=0; at<row.length-1; at++) {
    for (const [re, swap, kind] of rewrites) {
      const width = kind === 'slide' ? 2 : 4;
      const piece = row.slice(at,at+width);
      if (re.test(piece)) result.push({
        at: at+1, kind, from: piece, to: swap(piece),
        row: row.slice(0,at)+swap(piece)+row.slice(at+width)
      });
    }
  }
  return result;
}

// Second implementation enumerates a parcel block and checks destination cells.
function indexedMoves(row) {
  const result = new Set();
  for (let first=0; first<row.length; first++) {
    for (const count of [1,2]) {
      if (first+count>row.length || [...row.slice(first,first+count)].includes('.')) continue;
      for (const sign of [-1,1]) {
        const dest=first+sign*count;
        if (dest<0 || dest+count>row.length) continue;
        if (row.slice(dest,dest+count)!=='.'.repeat(count)) continue;
        const next=[...row];
        for(let j=0;j<count;j++) {
          next[first+j]='.';
          next[dest+count-1-j]=row[first+j];
        }
        result.add(next.join(''));
      }
    }
  }
  return [...result].sort();
}

function *allRows(s, prefix='') {
  if (!s.length) { yield prefix; return; }
  for (const c of new Set(s)) {
    const i=s.indexOf(c);
    yield *allRows(s.slice(0,i)+s.slice(i+1),prefix+c);
  }
}

function census(goal) {
  const dist=new Map([[goal,0]]);
  const ways=new Map([[goal,1]]);
  const queue=[goal];
  for (let i=0;i<queue.length;i++) {
    const p=queue[i];
    const d=dist.get(p)+1;
    for (const {row:q} of moves(p)) {
      if (!dist.has(q)) { dist.set(q,d); ways.set(q,0); queue.push(q); }
      if (dist.get(q)===d) ways.set(q,ways.get(q)+ways.get(p));
    }
  }
  return {dist,ways};
}

function shortest(from, goal, graph=census(goal)) {
  if (!graph.dist.has(from)) return null;
  const route=[];
  let p=from;
  while (p!==goal) {
    const step=moves(p).find(x=>graph.dist.get(x.row)===graph.dist.get(p)-1);
    route.push(step);
    p=step.row;
  }
  return route;
}

function verify(goal) {
  const stats=census(goal);
  let choices=0;
  let rows=0;
  for (const p of allRows(goal)) {
    rows++;
    const next=moves(p).map(x=>x.row).sort();
    assert.deepEqual(next,indexedMoves(p),p);
    assert.equal(next.length,new Set(next).size,p);
    choices+=next.length;
    for(const q of next) assert(indexedMoves(q).includes(p),p+': '+q);
    assert(stats.dist.has(p),p);
  }
  return {rows,choices,maxDist:Math.max(...stats.dist.values()),...stats};
}

const rooms={
  practice: {start:'B..AC',goal:'ABC..',minimum:5},
  closing: {start:'E.DCBA.',goal:'ABCDE..',minimum:22},
};

function verifyRooms() {
  const results={};
  for(const [name,{start,goal,minimum}] of Object.entries(rooms)) {
    const v=verify(goal);
    // Independent forward BFS from the start, only using indexedMoves.
    let layer=[start];
    const seen=new Set(layer);
    let counts=new Map([[start,1]]);
    let depth=0;
    while(!counts.has(goal)) {
      assert(layer.length,'goal unreachable');
      const next=new Map();
      for(const p of layer) for(const q of indexedMoves(p)) {
        if(!seen.has(q)) next.set(q,(next.get(q)||0)+counts.get(p));
      }
      layer=[...next.keys()];
      layer.forEach(p=>seen.add(p));
      counts=next; depth++;
    }
    assert.equal(depth,minimum);
    assert.equal(counts.get(goal),1);
    assert.equal(v.ways.get(start),1);
    assert.equal(v.dist.get(start),minimum);
    const route=shortest(start,goal,v);
    assert.equal(route.length,minimum);
    assert.equal(route.at(-1).row,goal);
    results[name]={rows:v.rows,choices:v.choices,minimum,maxDist:v.maxDist};
  }
  return results;
}

async function run(name) {
  const {start,goal}=rooms[name];
  const history=[start];
  const rl=require('node:readline').createInterface({input:process.stdin,
    output:process.stdout,terminal:!!process.stdin.isTTY,prompt:'> '});
  const show=()=>{
    const row=history.at(-1);
    console.log('Row: '+row+' | Goal: '+goal+' | Moves: '+(history.length-1));
    if(row===goal) { console.log('Sorted.'); return; }
    for(const x of moves(row)) console.log('  '+x.kind+' '+x.at+' : '+x.from+' → '+x.to);
  };
  console.log('Narrow Counter / '+name);
  console.log('Choose a listed move, or enter show, undo, reset, or quit.');
  show();
  rl.prompt();
  for await(const line of rl) {
    const command=line.trim().toLowerCase();
    if(command==='quit') break;
    if(command==='undo') { if(history.length>1) history.pop(); }
    else if(command==='reset') history.splice(1);
    else if(command!=='show'&&command!=='') {
      const row=history.at(-1);
      const step=row===goal?null:moves(row).find(x=>command===x.kind+' '+x.at);
      if(step) history.push(step.row);
      else console.log('Not a listed move; row unchanged.');
    }
    show(); rl.prompt();
  }
  rl.close();
}

module.exports={moves,indexedMoves,census,shortest,verify,verifyRooms,rooms};

if(require.main===module){
  const cmd=process.argv[2]||'practice';
  if(cmd==='--verify') console.log(JSON.stringify(verifyRooms(),null,2));
  else if(Object.hasOwn(rooms,cmd)) run(cmd).catch(e=>{console.error(e.message);process.exitCode=1;});
  else { console.error('Usage: node counter.cjs [practice|closing|--verify]'); process.exitCode=2; }
}
