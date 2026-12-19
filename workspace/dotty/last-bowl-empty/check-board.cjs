"use strict";
const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {spawnSync} = require("node:child_process");
const {join} = require("node:path");
const vm = require("node:vm");

const nodes = new Map();
let active;
function make() {
  return {
    dataset: {}, attributes: {}, children: [], textContent: "", innerHTML: "", disabled: false,
    style: {setProperty() {}}, classList: {toggle() {}},
    setAttribute(k,v) { this.attributes[k] = v; },
    append(b) { this.children.push(b); }, replaceChildren() { this.children = []; },
    focus() { active = this; }
  };
}
function get(id) {
  if (!nodes.has(id)) nodes.set(id, make());
  return nodes.get(id);
}
const html = readFileSync(join(__dirname,"play.html"),"utf8");
const source = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const model = vm.runInNewContext(source+"\n;({preview,rounds})",
  {document:{getElementById:get,createElement:make}});

const py = [
  'import json',
  'from itertools import cycle, islice',
  'from bowls import ROOMS, rows, pour',
  'for start, goal in ROOMS.values():',
  '    n=len(start)',
  '    for board in rows(sum(start), n):',
  '        for i in range(n):',
  '            order=list(islice(cycle([*range(i+1,n),*range(i)]),board[i]))',
  '            print(json.dumps([board,i,pour(board,i),order]))'
].join('\n');
const result = spawnSync(process.argv[2] || "python3",["-B","-c",py],{
  cwd:__dirname,encoding:"utf8",maxBuffer:2**22
});
assert.equal(result.status,0,result.stderr);
let depth=0;
for(const line of result.stdout.trim().split("\n")){
  const [board,i,counts,recipients]=JSON.parse(line);
  const before=board.slice();
  const got=model.preview(board,i);
  assert.equal(JSON.stringify(got),JSON.stringify(counts?{recipients,counts}:null));
  assert.deepEqual(board,before);
  depth++;
}
assert.equal(depth,9163);

const ring=()=>get("ring").children.slice(0,-1);
const reading=()=>ring().map(el=>Number(el.attributes["aria-label"].split(": ")[1].split(" ")[0]));
const count=()=>get("count").textContent;
const choose=i=>ring()[i-1].onclick();
const commit=()=>get("pour").onclick();
assert.deepEqual(reading(),[5,0,0]);
choose(2);
assert.equal(get("pour").disabled,true);
choose(1);
assert.equal(count(),"0 pours");
assert.equal(get("path").textContent,"Drop order: 2 → 3 → 2 → 3 → 2");
assert.equal(get("after").textContent,"After pouring: 0 · 3 · 2");
commit();
assert.equal(count(),"1 pour");
assert.equal(active,ring()[0]);
assert.deepEqual(reading(),[0,3,2]);
get("undo").onclick();
assert.equal(count(),"0 pours");
assert.deepEqual(reading(),[5,0,0]);
for(const i of [1,2,1,3]){choose(i);commit();}
assert.equal(get("status").textContent,"Target matched in 4 pours.");
get("rooms").children[1].onclick();
assert.deepEqual(reading(),[0,1,2,3,6]);
for(const i of [5,4,2,5,3,4,5,2,1]){choose(i);commit();}
assert.equal(get("status").textContent,"Target matched in 9 pours.");
get("reset").onclick();
assert.equal(count(),"0 pours");
assert.equal(active,ring()[1]);
get("rooms").children[0].onclick();
assert.deepEqual(reading(),[2,3,0]);
assert.equal(count(),"4 pours");
console.log(depth+" browser paths/counts matched Python; both playthroughs, empty input, focus, Undo, reset, and independent progress passed.");
