#!/usr/bin/env node
'use strict';

const capacity = 3;
function key(s) { return s.water.join('') + ':' + s.wind; }
function move(s, from) {
  const n = s.water.length;
  if (!Number.isInteger(from) || from < 0 || from >= n) return null;
  const to = (from + s.wind + n) % n;
  if (!s.water[from] || s.water[to] === capacity) return null;
  const water = s.water.slice();
  water[from]--; water[to]++;
  const reversed = water[from] === 0;
  return {water, wind: reversed ? -s.wind : s.wind, to, reversed};
}
function search(start) {
  const first = key(start);
  const seen = new Map([[first, {state:start, distance:0, ways:1, route:[]}]]);
  const queue = [first];
  for (let i = 0; i < queue.length; i++) {
    const current = seen.get(queue[i]);
    for (let from = 0; from < current.state.water.length; from++) {
      const next = move(current.state, from);
      if (!next) continue;
      const k = key(next), d = current.distance + 1;
      const old = seen.get(k);
      if (!old) {
        seen.set(k, {state:next, distance:d, ways:current.ways, route:[...current.route, from]});
        queue.push(k);
      } else if (old.distance === d) {
        old.ways += current.ways;
      }
    }
  }
  return seen;
}
function matching(nodes, goal) {
  const reaches = [...nodes.values()].filter(n => n.state.water.every((v,i) => v === goal[i]));
  const distance = Math.min(...reaches.map(n => n.distance));
  const best = reaches.filter(n => n.distance === distance);
  return { distance, ways:best.reduce((a,n)=>a+n.ways,0), route:best[0]?.route ?? [] };
}

const rooms = {
  inlet: {start:{water:[2,0,1],wind:1}, goal:[0,0,3]},
  basin: {start:{water:[3,3,0,0,0],wind:1}, goal:[0,0,3,3,0]},
};
const letter = index => String.fromCharCode(65 + index);
function describe(s, goal) {
  const counts = s.water.map((value,i)=>letter(i)+':'+value+'/'+goal[i]).join('  ');
  const arrow = s.wind === 1 ? 'clockwise' : 'counterclockwise';
  const options = s.water.map((_,i)=>{
    const m = move(s,i);
    return m ? letter(i)+'→'+letter(m.to)+(m.reversed?' (reverses)':'') : null;
  }).filter(Boolean);
  return `${counts}  |  ${arrow}\nAvailable: ${options.join(', ') || 'none'}`;
}
function cli(args, show = console.log) {
  const [name = 'inlet', ...choices] = args;
  if (!Object.hasOwn(rooms,name)) { show('Usage: node tide.cjs inlet|basin [A B ... | --solve]'); return 1; }
  const {start,goal} = rooms[name];
  if (choices.length===1 && choices[0]==='--solve') {
    const s = matching(search(start),goal);
    show(`${s.distance} transfers: ${s.route.map(letter).join(' ')} (${s.ways} shortest route)`);
    return 0;
  }
  let state = start;
  show(describe(state,goal));
  for (const raw of choices) {
    const from = /^[A-E]$/i.test(raw) ? raw.toUpperCase().charCodeAt(0)-65 : -1;
    const next = move(state,from);
    if (!next) { show('Blocked source: ' + raw); return 1; }
    show(letter(from)+'→'+letter(next.to)+(next.reversed?' · tide reversed':''));
    state = next;
    show(describe(state,goal));
  }
  if (state.water.every((v,i)=>v===goal[i])) show('Dock ready.');
  return 0;
}
module.exports = {rooms,key,move,search,matching,cli};
if (require.main === module) process.exitCode = cli(process.argv.slice(2));
