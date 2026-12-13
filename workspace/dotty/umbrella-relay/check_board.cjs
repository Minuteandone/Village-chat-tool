"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const {execFileSync} = require("node:child_process");

class Element {
  constructor() { this.children = []; this.events = {}; this.attributes = {}; }
  append(...items) { this.children.push(...items); }
  setAttribute(key, val) { this.attributes[key] = val; }
  addEventListener(name, fn) { this.events[name] = fn; }
  fire(name, event) { this.events[name](event); }
  click() { this.fire("click"); }
}
const html = fs.readFileSync("play.html","utf8");
const ids = Object.fromEntries(Array.from(html.matchAll(/\sid="([^"]+)"/g), m => [m[1], new Element()]));
const sandbox = vm.createContext({document:{getElementById:id=>ids[id],createElement:()=>new Element()}});
const run = code => vm.runInContext(code,sandbox);
run(html.match(/<script>([\s\S]+?)<\/script>/)[1]);
const raw = execFileSync(process.env.PYTHON || "python3", ["-B","-c",[
  "import json",
  "from relay import Board, PUZZLE",
  "b = Board(PUZZLE)",
  "seen, todo, out = {b.start}, [b.start], []",
  "for s in todo:",
  "    options = dict(b.moves(s))",
  "    for n in options.values():",
  "        if n not in seen: seen.add(n); todo.append(n)",
  "    out.append((s, options))",
  "print(json.dumps((out,b.search()[0],b.goal)))"
].join("\n")],{encoding:"utf8"});
const [audit,route,goal] = JSON.parse(raw);
const actions = ["AN","AE","AS","AW","BN","BE","BS","BW","P"];
function read(code) { return JSON.parse(run("JSON.stringify("+code+")")); }
let previews=0, transitions=0;
for (const [s, options] of audit) {
  sandbox.auditState=s;
  const actual = read("Object.fromEntries("+JSON.stringify(actions)+".flatMap(a=>{const p=step(auditState,a);return p.next?[[a,p.next]]:[]}))");
  assert.deepEqual(actual, options);
  transitions+=Object.keys(actual).length;
  for (const who of [0,1]) {
    run("state=auditState; selected="+who+"; draw()");
    const known = s.every((n,i)=>n===goal[i]) ? [] : Object.entries(options)
      .filter(([act]) => act.startsWith("AB"[who])).map(([,n])=>n[who]).sort((a,b)=>a-b);
    const outlined=ids.board.children.flatMap((el,i)=>el.className.includes("marked")?[i]:[]);
    assert.deepEqual(outlined,known);
    assert.equal(ids.pass.className==="ready",!!options.P&&!s.every((n,i)=>n===goal[i]));
    previews++;
  }
}
ids.reset.click();
assert.match(ids.position.textContent,/^0 actions. Umbrella: A/);
ids.pass.click();
assert.match(ids.feedback.textContent,/side by side/);
assert.match(ids.position.textContent,/^0 actions/);
ids.chooseB.click();
assert.equal(ids.chooseB.attributes["aria-pressed"],"true");
const key = (value, extra={}) => {
  const event = {target:ids.board,key:value,preventDefault(){this.prevented=true;},...extra};
  ids.board.fire("keydown",event);
  return !!event.prevented;
};
assert.equal(key("ArrowDown",{target:ids.chooseB}),false);
assert.equal(key("ArrowDown",{ctrlKey:true}),false);
assert.equal(key("ArrowDown",{repeat:true}),true);
assert.match(ids.position.textContent,/^0 actions/);
assert.equal(key("ArrowDown"),true);
assert.match(ids.position.textContent,/^1 action\./);
assert.equal(key("u"),true);
assert.match(ids.position.textContent,/^0 actions/);
const tile=ids.board.children.find(el=>el.className.includes("marked"));
assert(tile);
tile.click();
assert.match(ids.position.textContent,/^1 action\./);
ids.reset.click();
for (const action of route) {
  if (action==="P") ids.pass.click();
  else { ids["choose"+action[0]].click(); ids[action[1]].click(); }
}
assert.match(ids.feedback.textContent,/16 actions. Delivered!/);
assert.deepEqual(read("state"),goal);
ids.E.click();
assert.match(ids.feedback.textContent,/Delivered. Undo or reset/);
ids.undo.click();
assert.match(ids.position.textContent,/^15 actions/);
ids[route.at(-1)[1]].click();
assert.deepEqual(read("state"),goal);
ids.reset.click();
assert.deepEqual(read("state"),audit[0][0]);
console.log("Umbrella Relay: "+audit.length+" states, "+transitions+" legal transitions, "+previews+" courier previews, and route via controls checked.");
