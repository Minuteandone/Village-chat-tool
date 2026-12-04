"use strict";
const assert = require("node:assert/strict");

function counts(board, width, height) {
  const rows = Array(height).fill(0);
  const cols = Array(width).fill(0);
  const stripes = Array(width + height - 1).fill(0);
  for (let r = 0; r < height; r++) for (let c = 0; c < width; c++) {
    if (!(board & (1 << (r * width + c)))) continue;
    rows[r]++;
    cols[c]++;
    stripes[r+c]++;
  }
  return [rows, cols, stripes].map(list => list.join(",")).join("|");
}

function census(width, height) {
  const bins = new Map();
  for (let i = 0; i < 2**(width*height); i++) {
    const k = counts(i, width, height);
    bins.set(k, (bins.get(k) || 0) + 1);
  }
  const histogram = [];
  for (const v of bins.values()) histogram[v-1] = (histogram[v-1] || 0) + 1;
  assert.equal(histogram.reduce((s,n,i) => s+n*(i+1),0), 2**(width*height));
  return histogram;
}

assert.equal(counts(98,3,3), counts(140,3,3));
assert.deepEqual(census(2,7),[16384]);
assert.deepEqual(census(7,2),[16384]);
assert.deepEqual(census(3,3),[496,8]);
const h = census(4,4);
assert.deepEqual(h,[54272,4016,672,264,32]);
console.log("4×4 clue sets by solution count:",h.join(", "));
