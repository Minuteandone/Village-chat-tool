"use strict";
// Node.js only; no packages required.
const assert = require("node:assert/strict");

const start = "A", finish = "G";
const crossings = ["AB", "AC", "AD", "AE", "AF", "BC", "DE", "FG"];
const key = (a, b) => a < b ? a + b : b + a;
const tests = [
  path => path.includes("BC"),
  path => path.includes("AD"),
  path => path.indexOf("D") < path.indexOf("B"),
];

// Follow each unused crossing, regardless of its recorded direction.
function walk(path, remaining) {
  if (!remaining.length) return path.endsWith(finish) ? [path] : [];
  if (path.endsWith(finish)) return [];
  return remaining.flatMap(([a, b], i) => {
    const at = path.at(-1);
    const next = a === at ? b : b === at ? a : "";
    return next ? walk(path + next, remaining.filter((_, j) => i !== j)) : [];
  });
}

// Independently arrange the interior visits. Each arrival/departure
// consumes two incident edges; the endpoints spend one each.
function byVisitOrder() {
  const degrees = Object.create(null);
  for (const room of crossings.join("")) degrees[room] = (degrees[room] || 0) + 1;
  degrees[start]--;
  degrees[finish]--;
  const interior = Object.entries(degrees).flatMap(([room, degree]) => {
    assert.equal(degree % 2, 0);
    return Array(degree / 2).fill(room);
  });
  const valid = [];
  let visited = 0;
  function permute(order, rest) {
    if (!rest.length) {
      visited++;
      const path = start + order + finish;
      const pairs = Array.from(path.slice(1), (room, i) => key(path[i], room));
      if (pairs.sort().join(",") === crossings.slice().sort().join(",")) valid.push(path);
      return;
    }
    for (const room of new Set(rest)) {
      const i = rest.indexOf(room);
      permute(order + room, rest.slice(0, i).concat(rest.slice(i + 1)));
    }
  }
  permute("", interior);
  return { valid, visited };
}

const routes = walk(start, crossings);
const { valid, visited } = byVisitOrder();
assert.deepEqual(routes.slice().sort(), valid.sort());
assert.equal(routes.length, 8);
const keep = indices => routes.filter(path => indices.every(i => tests[i](path)));
const result = keep([0, 1, 2]);
assert.deepEqual(result, ["ADEABCAFG"]);
const omitOne = tests.map((_, i) => keep([0, 1, 2].filter(j => j !== i)).length);
assert.deepEqual(omitOne, [2, 2, 2]);
console.log(JSON.stringify({
  unorderedRoutes: routes.length,
  independentlyCheckedVisitOrders: visited,
  routesWithoutEachClue: omitOne,
  solution: result[0].split("").join(" → "),
}, null, 2));
