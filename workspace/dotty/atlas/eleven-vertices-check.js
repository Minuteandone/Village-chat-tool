// Check row 103's minimum witnesses using the reduced split-graph search.
// Run: node eleven-vertices-check.js
"use strict";

const N = 11;
const MASKS = Array.from({length: 1 << N}, (_, mask) => ({
  mask, vertices: Array.from({length: N}, (_, i) => i).filter(i => (mask >> i) & 1),
})).sort((u, v) => v.vertices.length - u.vertices.length);

function* compositions(total, count) {
  if (count === 1) { yield [total]; return; }
  for (let n = 0; n <= total; n++) {
    for (const rest of compositions(total - n, count - 1)) yield [n, ...rest];
  }
}

function makeGraph(c, counts) {
  const adj = Array.from({length: N}, () => []);
  const join = (a, b) => { adj[a].push(b); adj[b].push(a); };
  for (let i = 0; i < c; i++) for (let j = 0; j < i; j++) join(i, j);
  let next = c;
  for (const [i, count] of counts.entries()) {
    for (let k = 0; k < count; k++, next++) {
      for (let j = 0; j < c; j++) if (((i + 1) >> j) & 1) join(next, j);
    }
  }
  return adj;
}

function ecc(adj, start) {
  const d = Array(N).fill(-1), queue = [start];
  d[start] = 0;
  for (const a of queue) for (const b of adj[a]) if (d[b] < 0) {
    d[b] = d[a] + 1;
    queue.push(b);
  }
  if (queue.length !== N) throw Error("Disconnected graph");
  return Math.max(...d);
}

function isBipartite(adj, {mask, vertices}) {
  const color = Array(N).fill(-1);
  for (const start of vertices) {
    if (color[start] !== -1) continue;
    const queue = [start];
    color[start] = 0;
    for (const a of queue) for (const b of adj[a]) if ((mask >> b) & 1) {
      if (color[b] === color[a]) return false;
      if (color[b] === -1) { color[b] = 1 - color[a]; queue.push(b); }
    }
  }
  return true;
}

function* permutations(items) {
  if (!items.length) { yield []; return; }
  for (const a of items) {
    for (const rest of permutations(items.filter(b => a !== b))) yield [a, ...rest];
  }
}

function signature(c, counts) {
  const results = [];
  for (const perm of permutations(Array.from({length: c}, (_, i) => i))) {
    const rotated = Array(counts.length).fill(0);
    for (const [i, count] of counts.entries()) {
      let mask = 0;
      perm.forEach((dest, j) => { if (((i + 1) >> j) & 1) mask |= 1 << dest; });
      rotated[mask - 1] = count;
    }
    results.push(rotated.join(","));
  }
  return results.sort()[0];
}

function graph6(adj) {
  const bits = [];
  for (let j = 1; j < N; j++) for (let i = 0; i < j; i++) bits.push(+adj[j].includes(i));
  while (bits.length % 6) bits.push(0);
  let s = String.fromCharCode(N + 63);
  for (let i = 0; i < bits.length; i += 6) s += String.fromCharCode(
    63 + bits.slice(i, i + 6).reduce((v, b) => 2 * v + b, 0));
  return s;
}

let scanned = 0;
const classes = new Map();
for (const c of [2, 3]) {
  for (const counts of compositions(N - c, (1 << c) - 1)) {
    scanned++;
    const adj = makeGraph(c, counts);
    const sum = adj.reduce((s, _, i) => s + ecc(adj, i), 0);
    if (sum < 30) continue; // 29/11 < e; any connected graph has b-alpha >= 1.
    const alpha = MASKS.find(({mask, vertices}) =>
      vertices.every(i => adj[i].every(j => !((mask >> j) & 1)))).vertices.length;
    const b = MASKS.find(row => isBipartite(adj, row)).vertices.length;
    if (Math.log(sum / N) <= b - alpha) continue;
    // The proof uses a maximum independent set for the non-core side.
    if (alpha !== N - c) continue;
    if (sum !== 30 || b - alpha !== 1) throw Error("Unexpected invariants");
    const degreeCut = c === 2 ? 3 : 5;
    if (adj.some((row, i) => (row.length >= degreeCut) !== (i < c))) {
      throw Error("Unexpected core degrees");
    }
    const key = signature(c, counts);
    const id = c + ":" + key;
    if (!classes.has(id)) {
      const canonical = key.split(",").map(Number);
      classes.set(id, {core: c, neighborhoods: canonical, alpha, b, sum,
                       graph6: graph6(makeGraph(c, canonical))});
    }
  }
}
if (scanned !== 3058 || classes.size !== 10 ||
    [...classes.values()].filter(row => row.core === 2).length !== 4) {
  throw Error("Wrong census");
}
console.log(JSON.stringify({scanned, witnesses: [...classes.values()]}, null, 2));
