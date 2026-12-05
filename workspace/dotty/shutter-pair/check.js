"use strict";
// Run with Node. Enumerate command strings, not just reachable states.
const closed = [1, 3, 4];
const initial = [5, 0, 0];
const goal = ([amber, violet]) => amber === 4 && violet === 4;
function next([amber, violet, phase], command) {
  const delta = {L:-1, R:1, W:0}[command];
  function move(from, d) {
    const to = from + d;
    return to < 0 || to > 5 || (d !== 0 && Math.min(from, to) === closed[phase])
      ? from : to;
  }
  return [move(amber, delta), move(violet, -delta), (phase + 1) % 3];
}
let tested = [];
let layer = [["", initial]];
for (let depth = 0; depth <= 7; depth++) {
  const winners = layer.filter(([, state]) => goal(state)).map(([word]) => word);
  tested.push({depth, strings: layer.length, winners});
  if (depth === 7) break;
  layer = layer.flatMap(([word, state]) =>
    ["L","R","W"].map(c => [word+c, next(state, c)]));
}
if (tested.slice(0, 7).some(row => row.winners.length) ||
    tested[7].winners.join(",") !== "LLWRWLL") throw new Error("Unexpected solutions");
let state = initial;
const route = [[null, ...state]];
for (const command of tested[7].winners[0]) {
  state = next(state, command);
  route.push([command, ...state]);
}

function shortest(commands) {
  const seen = new Set([initial.join(",")]), queue = [[initial, 0]];
  for (const [s, distance] of queue) {
    if (goal(s)) return distance;
    for (const c of commands) {
      const t = next(s,c), key = t.join(",");
      if (seen.has(key)) continue;
      seen.add(key); queue.push([t, distance + 1]);
    }
  }
  return null;
}
const withoutWaiting = shortest(["L","R"]);
if (withoutWaiting !== 10) throw new Error("Unexpected no-wait distance");
console.log(JSON.stringify({tested, route, withoutWaiting}, null, 2));
