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
  return {tagName, disabled:false, children:[], handlers:{}, attrs:{},
    setAttribute(k,v){this.attrs[k]=v}, append(...children){this.children.push(...children)},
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
console.log("Offline board rebuilt exactly; tap, keyboard, forecast, blocks, wait, packet, undo, reset and 15-turn win verified.");
