"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { solve } = require("./weather.js");

// Read the actual paper map, not a second hand copy.
const page = fs.readFileSync(path.join(__dirname, "second-shelter.md"), "utf8");
const rows = page.match(/^\d  [.#A-Za-z](?: [.#A-Za-z]){3}$/gm)
  .map(line => line.slice(3).replaceAll(" ", ""));
assert.equal(rows.length, 4);
assert.equal(rows.join("").match(/[SFP]/g).sort().join(""), "FPS");

// Enumerate distinct legal move strings through nine turns. This check uses
// coordinate strings and the printed weather row, not the engine's transitions.
const forecast = page.match(/^\| Weather \|([^\n]*)/m)[1].split("|").slice(0, -1).map(s => s.trim());
assert.equal(forecast.length, 10);
assert.deepEqual(forecast, ["Sun","Rain","Fog","Sun","Rain","Fog","Sun","Rain","Fog","Sun"]);
const labels = new Map();
for (const [y,row] of rows.entries()) {
  for (const [x,c] of [...row].entries()) labels.set("ABCD"[x] + (y + 1), c);
}
const entry = { r:"Rain", f:"Fog", F:"Fog", P:"Sun" };
const cmd = { U:[0,-1], D:[0,1], R:[1,0], L:[-1,0], W:[0,0] };
const [start] = [...labels].find(([,tile]) => tile === "S");
assert.equal(start, "A4");
function enumerate(allowWaits) {
  let open = [{pos:start, got:false, route:""}], wins = [];
  for (const arrival of forecast.slice(1)) {
    const next = [];
    for (const {pos,got,route} of open) {
      const [x,y] = [pos.charCodeAt(0), Number(pos[1])];
      for (const [k,[dx,dy]] of Object.entries(cmd)) {
        if (k === "W" && (!allowWaits || labels.get(pos) !== "H")) continue;
        const p = String.fromCharCode(x + dx) + (y + dy);
        const tile = labels.get(p);
        if (!tile || tile === "#" || (entry[tile] ?? arrival) !== arrival) continue;
        if (got && tile === "P") wins.push(route + k);
        else next.push({pos:p, got:got || tile === "F", route:route + k});
      }
    }
    open = next;
  }
  return { wins, open };
}
const { wins } = enumerate(true);
// No remaining paths after nine turns means no later no-wait win either.
assert.deepEqual(enumerate(false), { wins:[], open:[] });
assert.deepEqual(wins, ["RUWRURWDD"]);
assert.deepEqual(solve(rows), {path:wins[0], distance:9, ways:1});
assert.equal(solve(rows, false), null);
console.log("Second Shelter: one nine-turn route, two roof waits; waiting is necessary.");
