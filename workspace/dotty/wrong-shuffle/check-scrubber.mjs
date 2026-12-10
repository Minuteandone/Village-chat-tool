import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";

const html = readFileSync(new URL("./compare.html", import.meta.url), "utf8");
const script = html.match(/<script>([\s\S]+?)<\/script>/)[1];
class Element {
  constructor() {
    this.value = "";
    this.textContent = "";
    this.children = [];
    this.attrs = {};
    this.events = {};
    this.classList = {toggle: (name, on) => this.off = name === "off" && on};
  }
  replaceChildren(...items) { this.children = items; }
  setAttribute(name,value) { this.attrs[name] = value; }
  addEventListener(e,f) { this.events[e] = f; }
  fire(e) { this.events[e](); }
}
const els = new Map(Array.from(html.matchAll(/\bid="([^"]+)"/g),
  ([,key]) => [key, new Element()]));
const $ = k => { assert(els.has(k), k); return els.get(k); };
$("step").value = "40";
runInNewContext(script,{document:{getElementById:$,createElement: () => new Element()}});
assert.equal($("swap-summary").textContent, "49 of 52 cards are home. Out of place: 23, 38, 45.");
assert.equal($("jump40").attrs["aria-pressed"], "true");

// Follow each card by modular position rather than repeatedly dealing the two halves.
function expected(t, swapped) {
  const a = [];
  for (let card=0; card<52; card++) {
    let slot = card;
    for (let k=0; k<t; k++) {
      if (slot !== 51) slot = (2*slot) % 51;
      if (swapped && (slot === 22 || slot === 23)) slot = 45-slot;
    }
    a[slot] = card + 1;
  }
  return a;
}
for (let t=0; t<=120; t++) {
  $("step").value = String(t);
  $("step").fire("input");
  assert.equal($("position").textContent,String(t));
  for (const [id,swapped] of [["base",false],["swap",true]]) {
    const want = expected(t,swapped);
    assert.deepEqual($(id).children.map(x=>+x.textContent),want);
    assert.deepEqual($(id).children.map(x=>x.off),want.map((card,i)=>card!==i+1));
  }
  assert.equal($("prev").disabled,t===0);
  assert.equal($("next").disabled,t===120);
}
for (const t of [8,40,120,0]) {
  $("jump"+t).fire("click");
  assert.equal($("step").value,String(t));
  assert.equal($("jump"+t).attrs["aria-pressed"],"true");
}
$("next").fire("click");
assert.equal($("step").value,"1");
$("prev").fire("click");
assert.equal($("step").value,"0");
console.log("Shuffle scrubber: 242 deck states, marked slots, jumps, and step controls checked.");
