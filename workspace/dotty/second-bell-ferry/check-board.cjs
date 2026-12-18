"use strict";
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const vm = require("node:vm");
const data = require("./rooms.json");
const html = readFileSync(join(__dirname, "play.html"), "utf8");
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const nodes = new Map();
function element() {
  return {
    children: [], textContent: "", attributes: {}, hidden: false, disabled: false,
    append(...kids) { this.children.push(...kids); },
    replaceChildren(...kids) { this.children = kids; },
    setAttribute(k, v) { this.attributes[k] = String(v); },
    focus() {},
  };
}
function get(id) {
  if (!nodes.has(id)) nodes.set(id, element());
  return nodes.get(id);
}
const page = vm.createContext({
  document: { getElementById: get, createElement: element },
});
vm.runInContext(code, page);
const js = (expression) => vm.runInContext(expression, page);
assert.deepEqual(JSON.parse(js("JSON.stringify(rooms)")), data);
let positions = 0, departures = 0, playable = 0;
for (const [name, r] of Object.entries(data)) {
  const stops = new Set(r.edges.flatMap(([a, b]) => [a, b]));
  for (const at of stops) {
    for (let t = 0; t < 2 * r.period; t++) {
      js("selected=" + JSON.stringify(name) + "; state[selected]=[{from:" +
        JSON.stringify(at) + ",to:" + JSON.stringify(at) + ",depart:" + (t-1) +
        ",arrive:" + t + ",kind:'Wait'}];render()");
      const decks = get("departures").children;
      const won = at === r.goal;
      const outgoing = won ? [] : r.edges.filter(([a]) => a === at);
      positions++;
      assert.equal(decks.length, outgoing.length);
      assert.equal(get("wait").disabled, won);
      assert.equal(get("stop").textContent, at);
      for (let i = 0; i < outgoing.length; i++) {
        const [, to, duration, phases] = outgoing[i];
        let depart = t;
        while (!phases.includes(depart % r.period)) depart++;
        const [label, button] = decks[i].children;
        const phrase = depart === t ? "departs now, arrives at " : "next departs at tick " +
          depart + ", arrives at ";
        assert.equal(label.textContent, to + ": " + phrase + (depart + duration) + ".");
        assert.equal(Boolean(button), depart === t);
        departures++;
        if (button) {
          assert.equal(button.textContent, "Sail to " + to);
          button.onclick();
          assert.equal(js("current().at"), to);
          assert.equal(js("current().t"), t + duration);
          get("undo").onclick();
          assert.equal(js("current().at"), at);
          assert.equal(js("current().t"), t);
          playable++;
        }
      }
    }
  }
}
console.log(positions + " board states, " + departures + " previews, " +
  playable + " sail-and-undo actions match both timetables.");
