"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const html = fs.readFileSync(path.join(__dirname, "board.html"), "utf8");
const md = fs.readFileSync(path.join(__dirname, "README.md"), "utf8");
const rows = [...md.matchAll(/^\| ([A-J]) \| (.+?) ↔ (.+?) \| ([1-4]) \|$/gm)]
  .map(([,id,left,right,dark]) => [id,left,right,Number(dark)]);
assert.deepEqual(rows.map(row => row[0]), [..."ABCDEFGHIJ"]);
const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(match => match[1]);
assert.equal(new Set(ids).size, ids.length, "unique ids");
assert.doesNotMatch(html, /<(?:script|link|img)\b[^>]+(?:src|href)\s*=/i);
const inline = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
assert.equal(inline.length, 1);
const script = new vm.Script(inline[0][1], {filename:"board.html"});

function makeDocument() {
  const nodes = new Map(ids.map(id => [id, {
    dataset: {}, attrs: {}, textContent: "", click: null,
    setAttribute(name, value) { this.attrs[name] = String(value); },
    addEventListener(name, fn) { assert.equal(name, "click"); this.click = fn; }
  }]));
  return {getElementById(id) {
    assert.ok(nodes.has(id), "missing HTML id " + id);
    return nodes.get(id);
  }};
}
function connected(mask, bell) {
  const root = new Map();
  const find = k => root.has(k) ? find(root.get(k)) : k;
  rows.forEach(([,a,b,dark],j) => {
    if ((mask >> j & 1) && dark !== bell) {
      const u = find(a), v = find(b);
      if (u !== v) root.set(u,v);
    }
  });
  return x => find(x) === find("Quay");
}
const docks = ["Reed Dock", "Glass Dock"];
let masks = 0, views = 0;
const winners = [];
for (let mask = 0; mask < 2 ** rows.length; mask++) {
  const used = rows.filter((_,j) => mask >> j & 1);
  if (used.length > 5) continue;
  const document = makeDocument();
  script.runInNewContext({ document }, { timeout: 200 });
  const get = id => document.getElementById(id);
  used.forEach(([id]) => get("strip-"+id).click());
  for (let bell = 1; bell <= 4; bell++) {
    get("bell-"+bell).click();
    assert.equal(get("view").textContent, "Paths on bell "+bell);
    const has = connected(mask,bell);
    rows.forEach(([id,a,b,dark],j) => {
      const selected = Boolean(mask >> j & 1);
      assert.equal(get("strip-"+id).attrs["aria-pressed"], String(selected));
      assert.equal(get("map-"+id).dataset.state,
        !selected ? "off" : dark === bell ? "dark" : has(a) || has(b) ? "carrying" : "isolated");
      assert.equal(get("state-"+id).textContent, !selected ? "Not picked"
        : dark === bell ? "Picked · dark" : has(a) || has(b) ? "Picked · carrying" : "Picked · isolated");
    });
    ["Quay","Ridge","Sluice","Reed Dock","Glass Dock"].forEach((place,i)=>
      assert.equal(get("node-"+i).dataset.linked,String(has(place))));
    docks.forEach((dock,j) => {
      assert.equal(get("status-"+bell+"-"+j).textContent, has(dock) ? "Linked" : "Unlinked");
      const line = get("path-"+j).textContent;
      if (!has(dock)) return assert.equal(line, "No lit path from the Quay.");
      const nodes = line.split(" → ");
      assert.equal(nodes[0],"Quay");
      assert.equal(nodes.at(-1),dock);
      assert.equal(new Set(nodes).size,nodes.length);
      nodes.slice(1).forEach((v,i) => assert.ok(used.some(([,a,b,dark]) =>
        dark !== bell && ((a===nodes[i] && b===v) || (b===nodes[i] && a===v))), line));
    });
    views++;
  }
  if (get("result").textContent.includes("solved")) winners.push(used.map(row=>row[0]).join(""));
  if (used.length === 5) {
    const [id] = rows.find((_,j) => !(mask >> j & 1));
    get("strip-"+id).click();
    assert.equal(get("strip-"+id).attrs["aria-pressed"], "false");
    assert.match(get("result").textContent, /Unpick/);
  }
  get("reset").click();
  assert.equal(get("bell-1").attrs["aria-pressed"],"true");
  assert.equal(get("budget").textContent,"0 of 5 strips picked · 0 of 4 bells fully linked");
  rows.forEach(([id]) => {
    assert.equal(get("strip-"+id).attrs["aria-pressed"], "false");
    assert.equal(get("map-"+id).dataset.state,"off");
  });
  masks++;
}
assert.deepEqual(winners,["BCFIJ"]);
assert.equal(masks,638);
assert.equal(views,2552);
console.log("Fourth Bell: 638 picks, 2,552 bell views, one winning plan; limit and reset verified.");
