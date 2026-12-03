// Exercise the shipped inline script using a small DOM test double.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

class Element {
  constructor() {
    this.children = [];
    this.handlers = {};
    this.attributes = {};
    this.dataset = {};
    this.classList = {toggle: (key, value) => { this.attributes[key] = value; }};
    this.value = "";
    this.textContent = "";
    this.disabled = false;
    this.innerHTML = "";
  }
  append(child) {
    this.children.push(child);
    if (child.value && !this.value) this.value = child.value;
  }
  setAttribute(key, value) { this.attributes[key] = value; }
  addEventListener(type, fn) { this.handlers[type] = fn; }
  querySelector() { return this.svg ??= new Element(); }
  click() { if (!this.disabled) this.handlers.click(); }
}
const nodes = new Map();
const document = {
  getElementById(id) {
    if (!nodes.has(id)) nodes.set(id, new Element());
    return nodes.get(id);
  },
  createElement() { return new Element(); },
};
const html = fs.readFileSync(path.join(__dirname, "play.html"), "utf8");
const source = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const ctx = vm.createContext({document, Option: function(label,value){this.label=label;this.value=value;}});
vm.runInContext(source, ctx);
const board = nodes.get("board"), status=nodes.get("status"), undo=nodes.get("undo");
const select = nodes.get("puzzle");
assert.equal(board.children.length, 16);
assert.equal(select.children.length, 6);
assert.equal(status.textContent, "24 loose ends");
const a1 = board.children[0];
const clue = nodes.get("clue");
nodes.get("hint").click();
assert.match(clue.textContent, /^[A-D][1-4]: [123] clockwise turns?\./);
assert.equal(board.children.filter(el => el.attributes.suggested).length,1);
assert.equal(status.textContent, "24 loose ends");
const description = a1.attributes["aria-label"];
a1.click();
assert.notEqual(a1.attributes["aria-label"], description);
assert.equal(clue.textContent, "");
assert.equal(undo.disabled, false);
undo.click();
assert.equal(a1.attributes["aria-label"], description);
assert.equal(undo.disabled, true);
const masks = vm.runInContext("JSON.stringify(PRESETS)", ctx);
assert.deepEqual(JSON.parse(masks), JSON.parse(fs.readFileSync(path.join(__dirname,"boards.json"),"utf8")));
const solve = "A1,A1,A1,B1,B1,C1,C1,C1,D1,D1,D1,A2,C2,D2,D2,D2,A3,A3,B3,A4,A4,B4,C4,D4,D4";
const byCell = Object.fromEntries(board.children.map(el => [el.dataset.cell,el]));
for (const move of solve.split(",")) byCell[move].click();
assert.match(status.textContent, /played the last chord/);
assert.equal(status.attributes.won, true);
nodes.get("hint").click();
assert.equal(clue.textContent, "The pipes are already in tune.");
undo.click();
assert.equal(status.attributes.won, false);
nodes.get("reset").click();
assert.equal(status.textContent, "24 loose ends");
select.value = "scarf";
select.handlers.change();
assert.equal(undo.disabled, true);
assert.equal(vm.runInContext("measure(Array.from({length:16},(_,i)=>i%2 ? 8 : 2)).won",ctx),false);
for (const el of board.children) assert.match(el.svg.innerHTML, /path/);
console.log("Play script: 6 checked presets, 16 buttons, turn, undo, solve, reset, and board switching.");
