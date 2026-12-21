"use strict";
const { readFileSync } = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const source = readFileSync(__dirname + "/play.html","utf8")
  .split("<script>")[1].split("// UI bindings")[0];
const { nextRooms, result } = vm.runInNewContext(source+"\n({nextRooms,result})");
const slips = ["BC","AF","AE","FG","AB","DE","AD","AC"];
const edgesSeen = new Set();
const endings = { unfinished:0, early:0, wrong:0, correct:0 };
let comparisons = 0;
function visit(path, left) {
  const at=path.at(-1);
  const candidates = at==="G" ? [] : left.filter(edge=>edge.includes(at));
  const rooms=candidates.map(edge=>edge.replace(at,"")).sort().join("");
  assert.equal(nextRooms(path).join(""), rooms);
  comparisons+=7;
  if(at!=="G")assert.equal(result(path),"unfinished");
  if(at==="G") {
    const valid=path==="ADEABCAFG";
    const expected=left.length?"early":valid?"correct":"wrong";
    assert.equal(result(path),expected);
    endings[expected]++;
  }
  for(const e of candidates) {
    edgesSeen.add(e);
    visit(path+e.replace(at,""),left.filter(x=>x!==e));
  }
}
visit("A",slips);
assert.equal(edgesSeen.size,8);
assert.deepEqual(endings,{unfinished:0,early:5,wrong:7,correct:1});
console.log({ comparisons, endings });
