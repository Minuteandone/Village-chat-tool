"use strict";

// A–E are the stations and the stamps they start with.
const calls = ["AB", "AC", "AD", "BC", "BE", "DE"];
const stations = "ABCDE";
const target = ["ABCDE", "ABCE", "ABCE", "ABCDE", "ABDE"];

function* permutations(items) {
  if (!items.length) yield [];
  for (let i = 0; i < items.length; i++) {
    for (const suffix of permutations(items.filter((_, j) => j !== i))) {
      yield [items[i], ...suffix];
    }
  }
}

let total = 0, boards = 0;
const firstHeard = {}, solutions = [];
for (const order of permutations(calls)) {
  total++;
  const heard = Object.fromEntries(Array.from(stations, s => [s, new Set([s])]));
  let when = null;
  for (const [i, [a, b]] of order.entries()) {
    const stamps = [...new Set([...heard[a], ...heard[b]])];
    heard[a] = new Set(stamps);
    heard[b] = new Set(stamps);
    if (when === null && heard.A.has("E")) when = i + 1;
  }
  if (![...stations].every((s, i) => [...heard[s]].sort().join("") === target[i])) continue;
  boards++;
  firstHeard[when] = (firstHeard[when] ?? 0) + 1;
  if (when === 4) solutions.push(order.join(" "));
}
if (total !== 720 || boards !== 11 || firstHeard[4] !== 1 ||
    firstHeard[5] !== 5 || firstHeard[6] !== 5 ||
    solutions.join(";") !== "AB BE BC AC DE AD") {
  throw new Error("Unexpected verification result");
}
console.log({ total, boards, firstHeard, solutions });
