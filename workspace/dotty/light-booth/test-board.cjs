"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const html = fs.readFileSync(__dirname+"/play.html","utf8");
assert.doesNotMatch(html,/<(?:script|link|img)\b[^>]+(?:src|href)=/i);
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
assert.equal(scripts.length,2);
assert.equal(scripts[0].trim(),fs.readFileSync(__dirname+"/desk.js","utf8").trim());
class El {
  constructor() { this.attrs={}; this.children=[]; this.dataset={}; this.disabled=false; }
  setAttribute(k,v) {this.attrs[k]=String(v);}
  addEventListener(k,f) {this[k+"Handler"]=f;}
  click() {if(!this.disabled) this.clickHandler?.();}
  focus() {}
}
const ids = Object.fromEntries([...html.matchAll(/id="([\w-]+)"/g)].map(m=>[m[1],new El()]));
for (const id of ["target","preview","switches"]) ids[id].children = Array.from({length:5},()=>new El());
ids.steps.children=Array.from({length:4},()=>new El());
const ctx=vm.createContext({window:{},document:{getElementById:id=>ids[id]}});
for (const s of scripts) vm.runInContext(s,ctx);
const press = letters => {
  for(const l of letters) ids.switches.children["ABCDE".indexOf(l)].click();
};
const status = () => ids.status.textContent;
const row = id => ids[id].children.map(e=>e.dataset.lit).join("");
assert.equal(row("target"),"10100");
assert.equal(row("preview"),"00000");
ids.set.click();
assert.match(status(),/not match/i);
press("AB");
assert.equal(row("preview"),"10100");
ids.set.click();
assert.equal(row("target"),"01100");
assert.deepEqual(ids.switches.children.map(e=>e.disabled),[true,true,false,false,false]);
ids.back.click();
assert.equal(row("preview"),"10100");
ids.clear.click();
assert.equal(row("preview"),"00000");
for (const letters of ["CDE","A","C","ABE"]) {press(letters);ids.set.click();}
assert.match(status(),/all four/i);
assert.equal(row("preview"),"01111");
assert.equal(ids.set.disabled,true);
ids.back.click();
assert.equal(ids.set.disabled,false);
ids.set.click();
assert.match(status(),/all four/i);
ids.reset.click();
assert.equal(row("target"),"10100");
assert.equal(row("preview"),"00000");
assert.equal(ids.switches.children.every(e=>e.attrs["aria-pressed"]==="false"),true);
console.log("Offline board: target/preview, wrong cue, cooldown, edit, final cue, and reset passed.");
