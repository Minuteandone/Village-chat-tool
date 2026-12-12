"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { execFileSync } = require("node:child_process");
const html = fs.readFileSync(path.join(__dirname, "play.html"), "utf8");
assert.equal(execFileSync(process.execPath, [path.join(__dirname,"render.cjs")], {encoding:"utf8"}), html);
assert.doesNotMatch(html, /<script\s+src|<link\s/i);
function el(tagName = "DIV") {
  return {tagName, disabled:false, children:[], handlers:{}, attrs:{}, style:{values:{},setProperty(k,v){this.values[k]=v}},
    setAttribute(k,v){this.attrs[k]=v}, append(...children){this.children.push(...children)}, replaceChildren(){this.children.length=0},
    addEventListener(k,v){this.handlers[k]=v}, click(){if(!this.disabled)this.handlers.click()}};
}
const ids = new Map([...html.matchAll(/id="([^"]+)"/g)].map(([,id])=>[id,el()]));
const get = id => ids.get(id);
const document = {...el(),getElementById:get,createElement:tag=>el(tag.toUpperCase())};
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], {document});
const press = key => {let used=false; document.handlers.keydown({key,preventDefault(){used=true}}); assert.ok(used);};
const board = get("board").children;
assert.equal(board.length,25);
assert.match(get("here").textContent,/Sun/); assert.match(get("next").textContent,/Rain/);
assert.match(board[21].attrs["aria-label"],/reachable/);
get("U").click(); assert.match(get("status-detail").textContent,/needs fog; your next weather is rain/);
assert.match(get("progress").textContent,/Turn 0/);
get("W").click(); assert.match(get("status-detail").textContent,/only wait under a roof/);
board[21].click(); press("ArrowUp"); get("R").click(); get("W").click();
assert.match(get("status-head").textContent,/Waited under the roof/);
assert.match(get("here").textContent,/Rain/);
for(const a of "UUUL") get(a).click();
assert.match(get("status-head").textContent,/Packet collected/);
get("undo").click(); assert.match(get("progress").textContent,/Turn 7.*No packet/);
get("L").click();
for(const a of "RDDDDRR") get(a).click();
assert.match(get("status-head").textContent,/delivered in 15 turns/);
assert.equal(get("W").disabled,true);
get("undo").click(); assert.match(get("progress").textContent,/Turn 14.*Carrying/);
get("reset").click(); assert.match(get("progress").textContent,/Turn 0.*No packet/);
assert.equal(get("undo").disabled,true);
get("R").click();
get("shelter-route").click();
assert.equal(board.length,16);
assert.equal(get("board").style.values["--columns"],"4");
assert.match(get("board").attrs["aria-label"], /4 columns by 4 rows/);
assert.equal(get("shelter-route").attrs["aria-pressed"],"true");
assert.equal(get("main-route").attrs["aria-pressed"],"false");
assert.match(get("progress").textContent,/Turn 0 \/ target 9/);
assert.match(board[12].attrs["aria-label"],/^A4.*you are here/);
get("U").click(); assert.match(get("progress").textContent,/Turn 0/);
board[13].click(); press("ArrowUp");
assert.match(board[9].attrs["aria-label"],/^B3.*you are here/);
// Focused controls must get their own Space action, not advance the weather.
for (const tag of ["BUTTON", "SUMMARY", "INPUT", "SELECT", "TEXTAREA"]) {
  let prevented=false;
  document.handlers.keydown({key:" ",target:{tagName:tag},preventDefault(){prevented=true}});
  assert.equal(prevented,false,"Space on "+tag+" must keep its native action");
  assert.match(get("progress").textContent,/Turn 2/);
}
for (const extra of [{defaultPrevented:true}, {shiftKey:true}, {ctrlKey:true}]) {
  document.handlers.keydown({key:" ",...extra,preventDefault(){assert.fail("should leave the event alone")}});
  assert.match(get("progress").textContent,/Turn 2/);
}
document.handlers.keydown({key:" ",repeat:true,preventDefault(){}});
assert.match(get("progress").textContent,/Turn 2/);
press(" ");
assert.match(get("here").textContent,/Sun/);
get("main-route").click();
assert.equal(board.length,25);
assert.equal(get("board").style.values["--columns"],"5");
assert.match(get("progress").textContent,/Turn 1 \/ target 15/);
assert.match(get("status-head").textContent,/Walked to B5/);
get("reset").click();
get("shelter-route").click();
assert.match(get("progress").textContent,/Turn 3 \/ target 9/);
assert.match(get("status-head").textContent,/Waited under the roof/);
get("shelter-route").click();
assert.match(get("progress").textContent,/Turn 3/);
for (const a of "RURWDD") get(a).click();
assert.match(get("status-head").textContent,/delivered in 9 turns/);
assert.match(get("status-detail").textContent,/shortest route/);
get("undo").click(); assert.match(get("progress").textContent,/Turn 8.*Carrying/);
get("shelter-route").click(); assert.match(get("progress").textContent,/Turn 8.*Carrying/);
get("main-route").click(); assert.match(get("progress").textContent,/Turn 0.*No packet/);
console.log("Offline board rebuilt exactly; input, blocked moves, and both wins verified. Switching routes preserves separate weather, packet and undo histories.");
