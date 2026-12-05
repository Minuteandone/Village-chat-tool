// Census of binary rhythms of lengths 1 through 13, up to shift and reversal.
"use strict";

const render = m => Array.from({length: 13}, (_, i) => i).filter(i => m & (1 << i));
function count(m) {
  let k = 0;
  while (m) { m &= m - 1; k++; }
  return k;
}
function rotate(m, d, n) {
  return ((m << d) | (m >>> (n - d))) & ((1 << n) - 1);
}
function reflect(m, n) {
  return render(m).reduce((v, p) => v | (1 << ((n - p) % n)), 0);
}
function orbit(m, n) {
  const images = new Set();
  const rev = reflect(m, n);
  for (let d = 0; d < n; d++) {
    images.add(rotate(m, d, n));
    images.add(rotate(rev, d, n));
  }
  return images;
}
function gaps(p, n) {
  return p.map((x, i) => (i + 1 === p.length ? n + p[0] : p[i + 1]) - x);
}
function scan(n) {
  const limit = 1 << n, buckets = new Map(), seen = new Set();
  let classes = 0;
  for (let m = 0; m < limit; m++) {
    if (seen.has(m)) continue;
    classes++;
    for (const v of orbit(m, n)) {
      if (seen.has(v)) throw Error("Orbits overlap");
      seen.add(v);
    }
    const p = render(m);
    const sums = Array(n).fill(0);
    for (const x of p) for (const y of p) sums[(y - x + n) % n]++;
    if (!sums.every((v, d) => v === count(m & rotate(m, d, n)))) {
      throw Error("Lag counters disagree");
    }
    const sig = sums.join(",");
    if (!buckets.has(sig)) buckets.set(sig, []);
    buckets.get(sig).push(m);
  }
  if (seen.size !== limit) throw Error("Not all masks covered");
  const pairs = {};
  let total = 0, first;
  for (const [sig, members] of buckets) {
    const k = Number(sig.split(",")[0]), b = members.length;
    if (b < 2) continue;
    const extra = b * (b - 1) / 2;
    pairs[k] = (pairs[k] ?? 0) + extra;
    total += extra;
    if (!first) {
      const [a, b] = members, [A, B] = [a, b].map(render);
      first = {A, B, lags: sig.split(",").map(Number),
               gapsA: gaps(A, n), gapsB: gaps(B, n),
               complement: orbit(a ^ (limit - 1), n).has(b)};
    }
  }
  return {steps: n, masks: limit, classes, total, byHits: pairs, first};
}

const rows = Array.from({length: 13}, (_, i) => scan(i + 1));
const totals = rows.map(x => x.total).join(",");
if (totals !== "0,0,0,0,0,0,0,1,0,3,0,23,6" ||
    rows[11].classes !== 224 ||
    !rows[7].first.complement || rows[12].first.complement) {
  throw Error("Unexpected census");
}
console.log(JSON.stringify(rows, null, 2));
