import assert from "node:assert/strict";
import {execFileSync} from "node:child_process";
import {readFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {runInNewContext} from "node:vm";

const here = fileURLToPath(new URL(".", import.meta.url));
const fixture = JSON.parse(execFileSync("python3", ["-B", "-c", `
import json
from itertools import product
from beacons import ROOMS, schedules
from test_beacons import observer
def fixture(room):
    _, n, s, rows = room
    return [[a, b, [tick for tick, _ in observer((a,b), rows)]]
            for a,b in product(schedules(n), schedules(s))]
print(json.dumps({k: fixture(v) for k,v in ROOMS.items()}))
`], {cwd: here, encoding: "utf8"}));
const html = readFileSync(new URL("./board.html", import.meta.url), "utf8");
const script = Array.from(html.matchAll(/<script>([\s\S]*?)<\/script>/g));
assert.equal(script.length, 1);

class Element {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.attrs = new Map();
    this.classes = new Set();
    this.classList = {toggle: (c, on) => on ? this.classes.add(c) : this.classes.delete(c)};
    this.events = new Map();
    this.value = "";
    this.textContent = "";
  }
  replaceChildren(...els) { this.children = els; }
  append(...els) { this.children.push(...els); }
  setAttribute(key, value) { this.attrs.set(key, value); }
  addEventListener(key, fn) { this.events.set(key, fn); }
  fire(key) { assert(this.events.has(key), this.tag + " " + key); this.events.get(key)(); }
}
const els = new Map(Array.from(html.matchAll(/<([\w-]+)[^>]*\bid="([^"]+)"/g),
  ([,tag,id]) => [id, new Element(tag)]));
const get = id => {
  assert(els.has(id), id);
  return els.get(id);
};
runInNewContext(script[0][1], {document: {getElementById: get, createElement: x => new Element(x)}});
function trigger(id, value) {
  const el = get(id);
  assert(el.children.some(x => String(x.value) === String(value)), id + ": " + value);
  el.value = String(value);
  el.fire("change");
}
const rows = () => get("reports").children;
const tickButton = row => row.children[0].children[0];
let count = 0;
for (const [room, cases] of Object.entries(fixture)) {
  trigger("room", room);
  assert.equal(get("status").textContent, "");
  assert.equal(tickButton(rows()[0]).attrs.get("aria-pressed"), "true");
  const hints = get("hints").children;
  assert.deepEqual(hints.map(x => x.tag), ["details", "details"]);
  assert(hints.every(x => !x.open && !x.attrs.has("open") && x.children[0].tag === "summary"));
  const hintKey = {glass: "tick 4", mile: "Ticks 0 and 3", shoal: "ticks 1 and 4"};
  assert(hints[0].children[1].textContent.includes(hintKey[room]));
  hints[0].open = true;
  const fog = rows().find(row => row.classes.has("fog"));
  assert.match(fog.children[1].textContent, /no observation/);
  tickButton(fog).fire("click");
  assert.equal(get("tick-label").textContent, "At tick " + tickButton(fog).textContent);
  assert.equal(tickButton(rows()[0]).attrs.get("aria-pressed"), "false");
  assert.equal(tickButton(fog).attrs.get("aria-pressed"), "true");
  let wins = 0;
  for (const [[np,nf],[sp,sf],bad] of cases) {
    for (const [id, value] of [["np",np],["nf",nf],["sp",sp],["sf",sf]]) trigger(id, value);
    assert.equal(get("status").textContent, "");
    get("check").fire("click");
    assert.deepEqual(rows().filter(x => x.classes.has("clash")).map(x => +tickButton(x).textContent), bad);
    assert.equal(fog.classes.has("clash"), false);
    if (bad.length) assert.equal(get("status").textContent, "Conflicts at ticks: " + bad.join(", ") + ".");
    else {
      assert.match(get("status").textContent, /Safe passage/);
      const lit = (p, f) => {
        const t = +tickButton(fog).textContent;
        for (let k = f; k <= t; k += p) if (k === t) return " lit";
        return " dark";
      };
      assert.equal(get("north-lamp").textContent, "North" + lit(np,nf));
      assert.equal(get("south-lamp").textContent, "South" + lit(sp,sf));
      wins++;
    }
    count++;
  }
  assert.equal(wins, 1);
  get("reset").fire("click");
  assert.equal(get("nf").value, "0");
  assert.equal(get("sf").value, "0");
  assert.equal(get("hints").children[0], hints[0]);
  assert.equal(hints[0].open, true);
  assert.equal(get("status").textContent, "");
  assert(!rows().some(x => x.classes.has("clash")));
}
assert.equal(count, 689);
trigger("room", "glass");
trigger("np", 4);
trigger("nf", 3);
trigger("np", 3);
assert.equal(get("nf").value, "0");
console.log("Beacons: all 689 dial settings, exact conflict ticks, fog selection, phase bounds, and reset passed.");
