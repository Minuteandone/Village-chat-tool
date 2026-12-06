"use strict";
const assert = require("node:assert/strict");

const stations = "ABCDE";
const pairs = [[0,1],[0,2],[0,3],[1,2],[1,4],[3,4]];
const close = [31,23,23,31,27];
const counts = Array(32).fill(0);
const witnesses = Array.from({length: 32}, () => new Set());
let orders = 0;

// Branch on each unused call, propagating five-bit stamp masks.
function visit(used, held, first, order) {
  if (used === 63) {
    orders++;
    if (first !== 4) return;
    const matches = held.reduce((m, v, i) => v === close[i] ? m | 1 << i : m, 0);
    const key = order.map(i => pairs[i].map(s => stations[s]).join("")).join(" ");
    for (let m = matches; ; m = (m - 1) & matches) {
      counts[m]++;
      witnesses[m].add(key);
      if (!m) break;
    }
    return;
  }
  for (const [i, [a,b]] of pairs.entries()) {
    if (used & 1 << i) continue;
    const after = held.slice();
    after[a] = after[b] = held[a] | held[b];
    visit(used | 1 << i, after, first || ((after[0] & 16) ? order.length + 1 : 0),
      [...order, i]);
  }
}
visit(0, [1,2,4,8,16], 0, []);
const name = m => [...stations].filter((_,i) => m & 1 << i).join("");
const minimal = counts.flatMap((n,m) => n === 1 &&
  [...stations].every((_,i) => !(m & 1 << i) || counts[m ^ 1 << i] !== 1)
  ? [name(m)] : []);
assert.equal(orders, 720);
assert.equal(counts[0], 144);
assert.deepEqual([1,2,4,8,16].map(m => counts[m]), [144,27,22,86,34]);
assert.equal(counts[15], 17); // Everything except E.
assert.deepEqual(minimal, ["CE","BDE"]);
assert.deepEqual([...witnesses[20]], ["AB BE BC AC DE AD"]);
assert.deepEqual([...witnesses[26]], [...witnesses[20]]);
console.log("720 call orders; 32 ledger subsets; only CE and BDE are minimal.");
